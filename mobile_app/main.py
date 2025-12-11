"""
offRez Mobile Application
Built with Kivy - Matching Web Design
"""

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.image import AsyncImage, Image
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.uix.floatlayout import FloatLayout
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.properties import StringProperty, NumericProperty
import requests
import json

# API Configuration
API_BASE = 'http://127.0.0.1:8000/api'
session = requests.Session()
current_user = None

# Color scheme - ONLY yellow, black, white, and blue
BLACK = (0, 0, 0, 1)
YELLOW = (1, 0.84, 0, 1)  # #FFD700
WHITE = (1, 1, 1, 1)
BLUE = (0.13, 0.59, 0.95, 1)  # #2196F3
LIGHT_GRAY = (0.97, 0.97, 0.97, 1)  # For backgrounds only
SHADOW_COLOR = (0, 0, 0, 0.1)

class ServiceCard(FloatLayout):
    """Custom service card matching web design"""
    def __init__(self, title, service_type, callback, **kwargs):
        super().__init__(**kwargs)
        # fixed size for the card (you can still place it in a GridLayout or other layout)
        self.size_hint = (None, None)
        self.size = (dp(180), dp(150))

        # store service metadata
        self.service_type = service_type
        self.callback = callback

        # canvas: draw shadow first so it's behind the card
        with self.canvas.before:
            Color(*SHADOW_COLOR)
            self.shadow_rect = RoundedRectangle(pos=(self.x + dp(2), self.y - dp(2)),
                                                size=self.size,
                                                radius=[dp(15)])
            Color(*WHITE)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(15)])

        # overlay (content) that will match the card's pos & size
        self.overlay = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(6))
        # force overlay to use absolute size/pos and match the card
        self.overlay.size = self.size
        self.overlay.pos = self.pos

        # keep overlay synced when card moves/resizes
        self.bind(pos=self._update_overlay, size=self._update_overlay)

        # Icon/Image area
        icon_box = BoxLayout(size_hint_y=0.55)  # portion of the card
        icon_label = Label(
            text='🏠',
            font_size='36sp',
            size_hint=(1, 1),
            halign='center',
            valign='middle',
            markup=True
        )
        # make sure the label text is centered
        icon_label.bind(size=lambda w, h: setattr(icon_label, 'text_size', w.size))
        icon_box.add_widget(icon_label)
        self.overlay.add_widget(icon_box)

        # Title area
        title_label = Label(
            text=title,
            font_size='15sp',
            bold=True,
            color=BLACK,
            size_hint_y=0.45,
            halign='center',
            valign='middle',
        )
        # Ensure wrapping inside the card width (padding accounted)
        def _set_title_text_size(instance, value):
            # use overlay width minus padding to compute text_size width
            padding_total = self.overlay.padding[0] * 2 if isinstance(self.overlay.padding, (list, tuple)) else self.overlay.padding * 2
            text_w = max(self.overlay.width - padding_total, dp(10))
            instance.text_size = (text_w, None)
        title_label.bind(size=_set_title_text_size)
        # call once to initialize
        _set_title_text_size(title_label, None)

        self.overlay.add_widget(title_label)

        # add overlay as a child so it will be drawn inside the card
        self.add_widget(self.overlay)

        # bind canvas rect updates when position/size change
        self.bind(pos=self._update_canvas, size=self._update_canvas)

    def _update_overlay(self, *args):
        # keep overlay exactly matching the card area
        self.overlay.pos = self.pos
        self.overlay.size = self.size

    def _update_canvas(self, *args):
        # update rectangles to follow widget geometry
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size
        self.shadow_rect.pos = (self.x + dp(2), self.y - dp(2))
        self.shadow_rect.size = self.size

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            # simple pressed visual (optional): you could animate or change color here
            if callable(self.callback):
                self.callback(self.service_type)
            return True
        return super().on_touch_down(touch)

class AccommodationCard(BoxLayout):
    """Custom accommodation card matching web design"""
    def __init__(self, accommodation, callback, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = dp(320)
        self.padding = dp(10)
        self.spacing = dp(5)
        
        # Card container with rounded corners
        card = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(300))
        
        with card.canvas.before:
            Color(*WHITE)
            self.WHITE = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(15)])
            Color(*SHADOW_COLOR)
            self.shadow = RoundedRectangle(
                pos=(card.pos[0] + dp(2), card.pos[1] - dp(2)),
                size=card.size,
                radius=[dp(15)]
            )
        
        card.bind(pos=self.update_card_canvas, size=self.update_card_canvas)
        self.card_widget = card
        
        # Image
        img_container = BoxLayout(size_hint_y=0.6)
        if accommodation.get('images') and len(accommodation['images']) > 0:
            img = AsyncImage(
                source=accommodation['images'][0]['image'],
                size_hint=(1, 1),
                allow_stretch=True,
                keep_ratio=True
            )
        else:
            img = Label(text='No Image', color=BLACK)
        img_container.add_widget(img)
        card.add_widget(img_container)
        
        # Content
        content = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(5), size_hint_y=0.4)
        
        # Title
        title = Label(
            text=accommodation['title'][:40] + '...' if len(accommodation['title']) > 40 else accommodation['title'],
            font_size='16sp',
            bold=True,
            color=BLACK,
            size_hint_y=None,
            height=dp(40),
            halign='left',
            valign='top',
            text_size=(dp(Window.width - 80), None)
        )
        content.add_widget(title)
        
        # Rating
        rating = round(accommodation.get('average_rating', 0))
        rating_text = '★' * rating + '☆' * (5 - rating)
        rating_label = Label(
            text=f"{rating_text} ({accommodation.get('reviews_count', 0)} reviews)",
            font_size='13sp',
            color=YELLOW,
            size_hint_y=None,
            height=dp(25),
            halign='left',
            valign='middle',
            text_size=(dp(Window.width - 80), None)
        )
        content.add_widget(rating_label)
        
        # Price and badges
        info_box = BoxLayout(size_hint_y=None, height=dp(30), spacing=dp(5))
        
        price_label = Label(
            text=f"${accommodation['price']}/mo",
            font_size='16sp',
            bold=True,
            color=YELLOW,
            size_hint_x=0.5,
            halign='left',
            valign='middle',
            text_size=(dp(Window.width - 80), None)
        )
        info_box.add_widget(price_label)
        
        # Badges
        badges = BoxLayout(size_hint_x=0.5, spacing=dp(3))
        badge1 = Label(
            text=accommodation['gender_type'][:6],
            font_size='11sp',
            color=WHITE,
            size_hint_x=0.5
        )
        with badge1.canvas.before:
            Color(*YELLOW)
            badge1.bg = RoundedRectangle(pos=badge1.pos, size=badge1.size, radius=[dp(5)])
        badge1.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                    size=lambda obj, val: setattr(obj.bg, 'size', val))
        badges.add_widget(badge1)
        
        info_box.add_widget(badges)
        content.add_widget(info_box)
        
        card.add_widget(content)
        
        # Touch handler
        self.accommodation = accommodation
        self.callback = callback
        
        self.add_widget(card)
    
    def update_card_canvas(self, instance, value):
        self.WHITE.pos = instance.pos
        self.WHITE.size = instance.size
        self.shadow.pos = (instance.pos[0] + dp(2), instance.pos[1] - dp(2))
        self.shadow.size = instance.size
    
    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.callback(self.accommodation)
            return True
        return super().on_touch_down(touch)


class StyledButton(Button):
    """Styled button matching web design"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = YELLOW
        self.color = BLACK
        self.bold = True
        self.font_size = '15sp'
        
        with self.canvas.before:
            Color(*YELLOW)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(10)])
        
        self.bind(pos=self.update_bg, size=self.update_bg)
    
    def update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'home'
        
        layout = BoxLayout(orientation='vertical', spacing=0)
        
        # Header with logo - matching web navbar
        header = BoxLayout(size_hint_y=0.12, padding=dp(15), spacing=dp(10))
        with header.canvas.before:
            Color(*WHITE)
            self.header_rect = RoundedRectangle(pos=header.pos, size=header.size, radius=[0])
            # Shadow
            Color(0, 0, 0, 0.1)
            self.header_shadow = Rectangle(pos=(header.pos[0], header.pos[1] - dp(2)), 
                                            size=(header.size[0], dp(4)))
        header.bind(pos=self.update_header_rect, size=self.update_header_rect)
        
        logo_label = Label(
            text='[color=000000]off[/color][color=FFD700]Rez[/color]',
            markup=True,
            font_size='28sp',
            bold=True,
            size_hint_x=0.7,
            halign='left',
            valign='middle'
        )
        logo_label.bind(size=logo_label.setter('text_size'))
        header.add_widget(logo_label)
        
        # Options icon (⚙)
        options_btn = Button(
            text='⚙',
            size_hint_x=0.15,
            background_color=WHITE,
            color=BLACK,
            font_size='24sp',
            bold=True
        )
        options_btn.bind(on_release=self.show_options)
        header.add_widget(options_btn)
        
        layout.add_widget(header)
        
        # Content area with background
        content_layout = BoxLayout(orientation='vertical', padding=0, spacing=0)
        with content_layout.canvas.before:
            Color(*LIGHT_GRAY)
            self.bg_rect = Rectangle(pos=content_layout.pos, size=content_layout.size)
        content_layout.bind(pos=self.update_bg_rect, size=self.update_bg_rect)
        
        # Title section
        title_box = BoxLayout(orientation='vertical', size_hint_y=0.15, padding=dp(10), spacing=dp(5))
        
        # main_title = Label(
        #     text='[color=000000]off[/color][color=FFD700]Rez[/color]',
        #     markup=True,
        #     font_size='32sp',
        #     bold=True,
        #     size_hint_y=0.6
        # )
        # title_box.add_widget(main_title)
        
        subtitle = Label(
            text='Find Your Perfect Accommodation',
            font_size='16sp',
            color=BLACK,
            size_hint_y=0.2
        )
        title_box.add_widget(subtitle)
        
        content_layout.add_widget(title_box)
        
        # Services Grid - matching web 2-column layout
        scroll = ScrollView(size_hint_y=0.85)
        grid_container = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(20), spacing=dp(20))
        grid_container.bind(minimum_height=grid_container.setter('height'))
        
        services = [
            ('🎓 Student Accommodation', 'student'),
            ('🏠 Long-term Accommodation', 'long_term'),
            ('📅 Short-term Accommodation', 'short_term'),
            ('🏢 Real Estate', 'real_estate'),
            ('🌴 Resorts', 'resort'),
            ('🏪 Shops to Rent', 'shop')
        ]
        
        # Create rows with 2 columns
        for i in range(0, len(services), 2):
            row = BoxLayout(size_hint_y=None, height=dp(150), spacing=dp(15))
            
            for j in range(2):
                if i + j < len(services):
                    service_name, service_type = services[i + j]
                    card = ServiceCard(service_name, service_type, self.go_to_service)
                    
                    # Center the card in its space
                    card_wrapper = BoxLayout()
                    card_wrapper.add_widget(card)
                    row.add_widget(card_wrapper)
                else:
                    row.add_widget(BoxLayout())  # Empty space
            
            grid_container.add_widget(row)
        
        scroll.add_widget(grid_container)
        content_layout.add_widget(scroll)
        
        layout.add_widget(content_layout)
        self.add_widget(layout)
    
    def update_header_rect(self, instance, value):
        self.header_rect.pos = instance.pos
        self.header_rect.size = instance.size
        self.header_shadow.pos = (instance.pos[0], instance.pos[1] - dp(2))
        self.header_shadow.size = (instance.size[0], dp(4))
    
    def update_bg_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size
    
    def go_to_service(self, service_type):
        if service_type == 'student':
            self.manager.get_screen('universities').load_universities()
            self.manager.current = 'universities'
        elif service_type in ['long_term', 'short_term']:
            self.manager.get_screen('cities').load_cities(service_type)
            self.manager.current = 'cities'
        else:
            self.manager.get_screen('accommodations').load_accommodations(service_type, '')
            self.manager.current = 'accommodations'
    
    def show_options(self, instance):
        """Show options menu matching web navbar"""
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(20))
        
        # Title
        title = Label(
            text='Options',
            font_size='24sp',
            bold=True,
            color=BLACK,
            size_hint_y=None,
            height=dp(50)
        )
        content.add_widget(title)
        
        # Buttons matching web navbar
        options = [
            ('About Us', self.show_about),
            ('Contact Us', self.show_contact),
            ('Dashboard', self.show_dashboard),
            ('Profile', self.show_profile),
            ('Login', self.show_login),
            ('Sign Up', self.show_signup)
        ]
        
        for text, callback in options:
            btn = Button(
                text=text,
                size_hint_y=None,
                height=dp(50),
                background_color=YELLOW,
                color=BLACK,
                bold=True,
                font_size='16sp'
            )
            btn.bind(on_release=lambda x, cb=callback: self.option_action(cb, popup))
            content.add_widget(btn)
        
        popup = Popup(
            title='',
            content=content,
            size_hint=(0.85, 0.75),
            separator_height=0
        )
        popup.open()
    
    def option_action(self, callback, popup):
        popup.dismiss()
        callback()
    
    def show_about(self):
        self.manager.current = 'about'
    
    def show_contact(self):
        self.manager.current = 'contact'
    
    def show_login(self):
        self.manager.current = 'login'
    
    def show_signup(self):
        self.manager.current = 'signup'
    
    def show_dashboard(self):
        if current_user:
            self.manager.current = 'dashboard'
        else:
            Popup(title='Error', content=Label(text='Please login first'), 
                    size_hint=(0.7, 0.3)).open()
    
    def show_profile(self):
        if current_user:
            self.manager.current = 'profile'
        else:
            Popup(title='Error', content=Label(text='Please login first'), 
                  size_hint=(0.7, 0.3)).open()


class UniversitiesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'universities'
        
        self.layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Header
        header = BoxLayout(size_hint_y=0.1, spacing=10)
        back_btn = Button(text='< Back', size_hint_x=0.3, on_release=self.go_back)
        title = Label(text='Select University', font_size='20sp', bold=True)
        header.add_widget(back_btn)
        header.add_widget(title)
        self.layout.add_widget(header)
        
        # List container
        self.scroll = ScrollView()
        self.list_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10, padding=10)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        self.layout.add_widget(self.scroll)
        
        self.add_widget(self.layout)
    
    def go_back(self, instance):
        self.manager.current = 'home'
    
    def load_universities(self):
        self.list_layout.clear_widgets()

        try:
            response = requests.get(f'{API_BASE}/universities/')
            data = response.json()

            for uni in data.get('results', []):
                # Outer container for the row
                card = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(110), padding=dp(10))

                # Inner card with styling (draw bg & shadow on the 'card' widget)
                inner_card = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(5), size_hint_y=None)
                inner_card.height = dp(90)

                # Draw bg and shadow on the outer 'card' so it's straightforward
                with card.canvas.before:
                    Color(*WHITE)
                    card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(12)])
                    Color(*SHADOW_COLOR)
                    card.shadow = RoundedRectangle(pos=(card.pos[0] + dp(2), card.pos[1] - dp(2)),
                                                size=card.size,
                                                radius=[dp(12)])
                # keep the rects synced to the card
                card.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                        size=lambda obj, val: setattr(obj.bg, 'size', val))
                card.bind(pos=lambda obj, val: setattr(obj.shadow, 'pos', (val[0] + dp(2), val[1] - dp(2))),
                        size=lambda obj, val: setattr(obj.shadow, 'size', val))

                # University name
                name_label = Label(
                    text=uni.get('name', 'Unknown'),
                    font_size='17sp',
                    bold=True,
                    color=BLACK,
                    size_hint_y=0.6,
                    halign='left',
                    valign='middle',
                    text_size=(Window.width - dp(80), None)
                )
                inner_card.add_widget(name_label)

                # City and fee
                info_box = BoxLayout(size_hint_y=0.4)
                city_label = Label(
                    text=f"📍 {uni.get('city', '')}",
                    font_size='13sp',
                    color=BLACK,
                    size_hint_x=0.6,
                    halign='left',
                    valign='middle',
                    text_size=(Window.width * 0.4, None)
                )
                fee_label = Label(
                    text=f"${uni.get('admin_fee_per_head', 0)}/student",
                    font_size='13sp',
                    bold=True,
                    color=YELLOW,
                    size_hint_x=0.4,
                    halign='right',
                    valign='middle',
                    text_size=(Window.width * 0.3, None)
                )
                info_box.add_widget(city_label)
                info_box.add_widget(fee_label)
                inner_card.add_widget(info_box)

                # Add inner card into the outer container
                card.add_widget(inner_card)

                # Make a transparent overlay button to capture taps;
                # bind its pos/size to the card so they move together
                touch_overlay = Button(
                    background_color=(0, 0, 0, 0),
                    size_hint=(1, 1)
                )
                # Ensure overlay follows card geometry
                def _sync_overlay_pos_size(instance, value):
                    touch_overlay.pos = card.pos
                    touch_overlay.size = card.size
                card.bind(pos=_sync_overlay_pos_size, size=_sync_overlay_pos_size)
                # Hook up the selection callback
                touch_overlay.bind(on_release=lambda x, u=uni: self.select_university(u))

                card.add_widget(touch_overlay)
                self.list_layout.add_widget(card)

        except Exception as e:
            error_label = Label(
                text=f'Error loading universities:\n{str(e)}',
                color=(1, 0, 0, 1),
                font_size='14sp'
            )
            self.list_layout.add_widget(error_label)

    def select_university(self, university):
        self.manager.get_screen('accommodations').load_accommodations('student', f"university={university['id']}", university['name'])
        self.manager.current = 'accommodations'


class CitiesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'cities'
        self.service_type = ''
        
        self.layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Header
        header = BoxLayout(size_hint_y=0.1, spacing=10)
        back_btn = Button(text='< Back', size_hint_x=0.3, on_release=self.go_back)
        self.title_label = Label(text='Select City', font_size='20sp', bold=True)
        header.add_widget(back_btn)
        header.add_widget(self.title_label)
        self.layout.add_widget(header)
        
        # List container
        self.scroll = ScrollView()
        self.list_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10, padding=10)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        self.layout.add_widget(self.scroll)
        
        self.add_widget(self.layout)
    
    def go_back(self, instance):
        self.manager.current = 'home'
    
    def load_cities(self, service_type):
        self.service_type = service_type
        self.list_layout.clear_widgets()
        
        try:
            response = requests.get(f'{API_BASE}/cities/')
            data = response.json()
            
            for city in data.get('results', []):
                btn = Button(
                    text=f"{city['name']}\n{city['country']}",
                    size_hint_y=None,
                    height=100,
                    background_color=YELLOW,
                    color=BLACK
                )
                btn.bind(on_release=lambda x, c=city: self.select_city(c))
                self.list_layout.add_widget(btn)
        except Exception as e:
            error_label = Label(text=f'Error loading cities: {str(e)}', color=(1, 0, 0, 1))
            self.list_layout.add_widget(error_label)
    
    def select_city(self, city):
        self.manager.get_screen('accommodations').load_accommodations(self.service_type, f"city={city['id']}", city['name'])
        self.manager.current = 'accommodations'


class AccommodationsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'accommodations'
        self.acc_type = ''
        self.extra_params = ''
        self.location_name = ''
        
        self.layout = BoxLayout(orientation='vertical', spacing=0)
        
        # Header - matching web navbar
        header = BoxLayout(size_hint_y=0.08, padding=dp(15), spacing=dp(10))
        with header.canvas.before:
            Color(*WHITE)
            header.bg = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                   size=lambda obj, val: setattr(obj.bg, 'size', val))
        
        back_btn = Button(
            text='← Back',
            size_hint_x=0.3,
            background_color=LIGHT_GRAY,
            color=BLACK,
            font_size='14sp'
        )
        back_btn.bind(on_release=self.go_back)
        header.add_widget(back_btn)
        
        self.title_label = Label(
            text='Accommodations',
            font_size='18sp',
            bold=True,
            color=BLACK,
            size_hint_x=0.7
        )
        header.add_widget(self.title_label)
        
        self.layout.add_widget(header)
        
        # Content area with background
        content_area = BoxLayout(orientation='vertical', spacing=0)
        with content_area.canvas.before:
            Color(*LIGHT_GRAY)
            content_area.bg = Rectangle(pos=content_area.pos, size=content_area.size)
        content_area.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                         size=lambda obj, val: setattr(obj.bg, 'size', val))
        
        # Search bar
        search_container = BoxLayout(size_hint_y=0.09, padding=dp(15), spacing=dp(10))
        
        self.search_input = TextInput(
            hint_text='Search accommodations...',
            multiline=False,
            size_hint_x=0.75,
            font_size='14sp',
            padding=[dp(15), dp(10)]
        )
        
        search_btn = StyledButton(
            text='🔍',
            size_hint_x=0.25,
            font_size='20sp'
        )
        search_btn.bind(on_release=self.search)
        
        search_container.add_widget(self.search_input)
        search_container.add_widget(search_btn)
        content_area.add_widget(search_container)
        
        # List container
        self.scroll = ScrollView(size_hint_y=0.73)
        self.list_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(5), padding=dp(10))
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        content_area.add_widget(self.scroll)
        
        # Filter bar - fixed at bottom (matching web: 0%, 100%, 10%)
        filter_bar = BoxLayout(size_hint_y=0.1, padding=dp(5))
        with filter_bar.canvas.before:
            Color(*WHITE)
            filter_bar.bg = Rectangle(pos=filter_bar.pos, size=filter_bar.size)
            Color(0, 0, 0, 0.1)
            filter_bar.shadow = Rectangle(pos=(filter_bar.pos[0], filter_bar.pos[1] + filter_bar.size[1]), 
                                         size=(filter_bar.size[0], dp(2)))
        filter_bar.bind(pos=lambda obj, val: (setattr(obj.bg, 'pos', val), setattr(obj.shadow, 'pos', (val[0], val[1] + obj.size[1]))),
                       size=lambda obj, val: (setattr(obj.bg, 'size', val), setattr(obj.shadow, 'size', (val[0], dp(2)))))
        
        filter_scroll = ScrollView(do_scroll_y=False, do_scroll_x=True)
        filter_box = BoxLayout(size_hint=(None, 1), spacing=dp(8), padding=[dp(10), 0])
        filter_box.bind(minimum_width=filter_box.setter('width'))
        
        filters = [
            ('Boys Only', YELLOW),
            ('Girls Only', YELLOW),
            ('All', YELLOW),
            ('Mixed', YELLOW),
            ('Single', YELLOW),
            ('2 Share', YELLOW),
            ('Overnight', BLUE)
        ]
        
        for filter_name, btn_color in filters:
            btn = Button(
                text=filter_name,
                size_hint=(None, 0.8),
                width=dp(85),
                font_size='12sp',
                background_normal='',
                background_color=btn_color,
                color=BLACK if btn_color == YELLOW else WHITE,
                bold=True
            )
            btn.bind(on_release=lambda x, f=filter_name: self.apply_filter(f))
            filter_box.add_widget(btn)
        
        filter_scroll.add_widget(filter_box)
        filter_bar.add_widget(filter_scroll)
        
        content_area.add_widget(filter_bar)
        self.layout.add_widget(content_area)
        
        self.add_widget(self.layout)
    
    def go_back(self, instance):
        self.manager.current = 'home'
    
    def search(self, instance):
        self.load_accommodations(self.acc_type, self.extra_params, self.location_name)
    
    def apply_filter(self, filter_name):
        filter_map = {
            'Boys Only': 'gender=boys',
            'Girls Only': 'gender=girls',
            'All': 'gender=all',
            'Mixed': 'gender=mixed',
            'Single Room': 'room_type=single',
            '2 Sharing': 'room_type=sharing2',
            'Overnight': 'overnight=true'
        }
        
        filter_param = filter_map.get(filter_name, '')
        if filter_param:
            params = f"{self.extra_params}&{filter_param}" if self.extra_params else filter_param
            self.load_accommodations(self.acc_type, params, self.location_name)
    
    def load_accommodations(self, acc_type, extra_params, location_name=''):
        self.acc_type = acc_type
        self.extra_params = extra_params
        self.location_name = location_name
        self.title_label.text = location_name if location_name else 'Accommodations'
        self.list_layout.clear_widgets()
        
        # Add loading indicator
        loading = Label(text='Loading...', color=BLACK)
        self.list_layout.add_widget(loading)
        
        try:
            search_term = self.search_input.text if hasattr(self, 'search_input') else ''
            url = f'{API_BASE}/accommodations/?type={acc_type}&{extra_params}'
            if search_term:
                url += f'&search={search_term}'
            
            response = requests.get(url)
            data = response.json()
            
            # Clear loading
            self.list_layout.clear_widgets()
            
            if data.get('results'):
                for acc in data.get('results', []):
                    # Use the new AccommodationCard widget
                    card = AccommodationCard(acc, self.show_detail)
                    self.list_layout.add_widget(card)
            else:
                no_results = Label(
                    text='No accommodations found',
                    font_size='16sp',
                    color=BLACK,
                    size_hint_y=None,
                    height=dp(100)
                )
                self.list_layout.add_widget(no_results)
                
        except Exception as e:
            self.list_layout.clear_widgets()
            error_label = Label(
                text=f'Error loading accommodations:\n{str(e)}',
                color=(1, 0, 0, 1),
                font_size='14sp',
                size_hint_y=None,
                height=dp(100)
            )
            self.list_layout.add_widget(error_label)
    
    def show_detail(self, accommodation):
        # Handle both dict and accommodation object
        acc_id = accommodation.get('id') if isinstance(accommodation, dict) else accommodation.id
        self.manager.get_screen('detail').load_detail(acc_id)
        self.manager.current = 'detail'


class DetailScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'detail'
        self.accommodation = None
        
        self.layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Header
        header = BoxLayout(size_hint_y=0.08, spacing=10)
        back_btn = Button(text='< Back', size_hint_x=0.3, on_release=self.go_back)
        header.add_widget(back_btn)
        self.layout.add_widget(header)
        
        # Content scroll
        self.scroll = ScrollView()
        self.content_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10, padding=10)
        self.content_layout.bind(minimum_height=self.content_layout.setter('height'))
        self.scroll.add_widget(self.content_layout)
        self.layout.add_widget(self.scroll)
        
        self.add_widget(self.layout)
    
    def go_back(self, instance):
        self.manager.current = 'accommodations'
    
    def load_detail(self, accommodation_id):
        self.content_layout.clear_widgets()
        
        try:
            response = requests.get(f'{API_BASE}/accommodations/{accommodation_id}/', cookies=session.cookies)
            self.accommodation = response.json()
            
            # Image carousel/slider
            if self.accommodation.get('images') and len(self.accommodation['images']) > 0:
                img_container = BoxLayout(size_hint_y=None, height=dp(300))
                img = AsyncImage(
                    source=self.accommodation['images'][0]['image'],
                    allow_stretch=True,
                    keep_ratio=True
                )
                img_container.add_widget(img)
                self.content_layout.add_widget(img_container)
            
            # Content card
            content_card = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(20), spacing=dp(15))
            content_card.bind(minimum_height=content_card.setter('height'))
            
            with content_card.canvas.before:
                Color(*WHITE)
                self.content_bg = RoundedRectangle(pos=content_card.pos, size=content_card.size, radius=[dp(15), dp(15), 0, 0])
            content_card.bind(pos=lambda obj, val: setattr(self.content_bg, 'pos', val),
                            size=lambda obj, val: setattr(self.content_bg, 'size', val))
            
            # Title
            title = Label(
                text=self.accommodation['title'],
                font_size='22sp',
                bold=True,
                size_hint_y=None,
                height=dp(60),
                color=BLACK,
                halign='left',
                valign='top',
                text_size=(Window.width - dp(40), None)
            )
            content_card.add_widget(title)
            
            # Rating and price row
            rating_price_box = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
            
            # Rating
            rating_text = '★' * round(self.accommodation.get('average_rating', 0))
            rating_text += '☆' * (5 - round(self.accommodation.get('average_rating', 0)))
            reviews_count = len(self.accommodation.get('reviews', []))
            rating = Label(
                text=f"{rating_text} ({reviews_count})",
                font_size='14sp',
                size_hint_x=0.6,
                color=YELLOW,
                halign='left',
                valign='middle'
            )
            rating.bind(size=rating.setter('text_size'))
            rating_price_box.add_widget(rating)
            
            # Price
            price = Label(
                text=f"${self.accommodation['price']}/mo",
                font_size='24sp',
                bold=True,
                color=YELLOW,
                size_hint_x=0.4,
                halign='right',
                valign='middle'
            )
            price.bind(size=price.setter('text_size'))
            rating_price_box.add_widget(price)
            
            content_card.add_widget(rating_price_box)
            
            # Description
            desc = Label(
                text=self.accommodation['description'],
                size_hint_y=None,
                font_size='15sp',
                color=BLACK,
                halign='left',
                valign='top',
                text_size=(Window.width - dp(40), None)
            )
            desc.bind(texture_size=lambda obj, val: setattr(obj, 'height', val[1]))
            content_card.add_widget(desc)
            
            # Property details section
            details_header = Label(
                text='Property Details',
                font_size='18sp',
                bold=True,
                size_hint_y=None,
                height=dp(40),
                color=BLACK,
                halign='left',
                valign='middle'
            )
            details_header.bind(size=details_header.setter('text_size'))
            content_card.add_widget(details_header)
            
            # Details grid
            details_grid = GridLayout(cols=2, size_hint_y=None, height=dp(120), spacing=dp(10))
            
            detail_items = [
                ('Gender', self.accommodation['gender_type']),
                ('Room Type', self.accommodation['room_type']),
                ('Available', str(self.accommodation['available_spaces']) + ' spaces'),
                ('Distance', f"{self.accommodation.get('distance_to_campus', 'N/A')}km")
            ]
            
            for label_text, value_text in detail_items:
                detail_box = BoxLayout(orientation='vertical', padding=dp(10))
                with detail_box.canvas.before:
                    Color(*LIGHT_GRAY)
                    detail_box.bg = RoundedRectangle(pos=detail_box.pos, size=detail_box.size, radius=[dp(8)])
                detail_box.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                              size=lambda obj, val: setattr(obj.bg, 'size', val))
                
                label = Label(text=label_text, font_size='12sp', color=BLACK, size_hint_y=0.4)
                value = Label(text=value_text, font_size='14sp', bold=True, color=BLACK, size_hint_y=0.6)
                detail_box.add_widget(label)
                detail_box.add_widget(value)
                details_grid.add_widget(detail_box)
            
            content_card.add_widget(details_grid)
            
            # Badges
            badges_box = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5))
            
            for badge_text in [self.accommodation['gender_type'], self.accommodation['room_type']]:
                badge = Label(text=badge_text, font_size='12sp', color=BLACK, size_hint_x=None, width=dp(80))
                with badge.canvas.before:
                    Color(*YELLOW)
                    badge.bg = RoundedRectangle(pos=badge.pos, size=badge.size, radius=[dp(5)])
                badge.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                         size=lambda obj, val: setattr(obj.bg, 'size', val))
                badges_box.add_widget(badge)
            
            if self.accommodation.get('overnight_allowed'):
                badge = Label(text='Overnight', font_size='12sp', color=WHITE, size_hint_x=None, width=dp(80))
                with badge.canvas.before:
                    Color(*BLUE)
                    badge.bg = RoundedRectangle(pos=badge.pos, size=badge.size, radius=[dp(5)])
                badge.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                         size=lambda obj, val: setattr(obj.bg, 'size', val))
                badges_box.add_widget(badge)
            
            badges_box.add_widget(BoxLayout())  # Spacer
            content_card.add_widget(badges_box)
            
            # Amenities Section
            if self.accommodation.get('amenities') and len(self.accommodation['amenities']) > 0:
                amenities_header = Label(
                    text='Amenities',
                    font_size='18sp',
                    bold=True,
                    size_hint_y=None,
                    height=dp(40),
                    color=BLACK,
                    halign='left',
                    valign='middle'
                )
                amenities_header.bind(size=amenities_header.setter('text_size'))
                content_card.add_widget(amenities_header)
                
                # Amenities list
                amenities_list = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(5))
                amenities_list.bind(minimum_height=amenities_list.setter('height'))
                
                for amenity in self.accommodation['amenities']:
                    amenity_item = Label(
                        text=f'• {amenity}',
                        font_size='14sp',
                        color=BLACK,
                        size_hint_y=None,
                        height=dp(30),
                        halign='left',
                        valign='middle'
                    )
                    amenity_item.bind(size=amenity_item.setter('text_size'))
                    amenities_list.add_widget(amenity_item)
                
                content_card.add_widget(amenities_list)
            
            # Contact button
            contact_btn = StyledButton(
                text='📞 Contact Landlord',
                size_hint_y=None,
                height=dp(60)
            )
            contact_btn.bind(on_release=self.contact_landlord)
            content_card.add_widget(contact_btn)
            
            # Map placeholder
            map_box = BoxLayout(size_hint_y=None, height=dp(200), padding=dp(10))
            with map_box.canvas.before:
                Color(*LIGHT_GRAY)
                map_box.bg = RoundedRectangle(pos=map_box.pos, size=map_box.size, radius=[dp(10)])
            map_box.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                        size=lambda obj, val: setattr(obj.bg, 'size', val))
            
            map_label = Label(
                text='📍 Map Location\n(Available after admin fee payment)',
                font_size='14sp',
                color=BLACK
            )
            map_box.add_widget(map_label)
            content_card.add_widget(map_box)
            
            # Reviews section
            reviews_title = Label(
                text='Reviews',
                font_size='20sp',
                bold=True,
                size_hint_y=None,
                height=dp(50),
                color=BLACK,
                halign='left',
                valign='middle'
            )
            reviews_title.bind(size=reviews_title.setter('text_size'))
            content_card.add_widget(reviews_title)
            
            # Add review button
            if current_user:
                add_review_btn = Button(
                    text='➕ Add Your Review',
                    size_hint_y=None,
                    height=dp(50),
                    background_color=LIGHT_GRAY,
                    color=BLACK
                )
                add_review_btn.bind(on_release=self.show_review_form)
                content_card.add_widget(add_review_btn)
            
            # Reviews list
            if self.accommodation.get('reviews'):
                for review in self.accommodation.get('reviews', []):
                    review_card = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(120), padding=dp(15), spacing=dp(5))
                    with review_card.canvas.before:
                        Color(*LIGHT_GRAY)
                        review_card.bg = RoundedRectangle(pos=review_card.pos, size=review_card.size, radius=[dp(10)])
                    review_card.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                                   size=lambda obj, val: setattr(obj.bg, 'size', val))
                    
                    # Header with username and rating
                    review_header = BoxLayout(size_hint_y=0.3)
                    username_label = Label(
                        text=review['username'],
                        font_size='14sp',
                        bold=True,
                        color=BLACK,
                        size_hint_x=0.6,
                        halign='left',
                        valign='middle'
                    )
                    username_label.bind(size=username_label.setter('text_size'))
                    
                    rating_stars = Label(
                        text='★' * review['rating'],
                        font_size='14sp',
                        color=YELLOW,
                        size_hint_x=0.4,
                        halign='right',
                        valign='middle'
                    )
                    rating_stars.bind(size=rating_stars.setter('text_size'))
                    
                    review_header.add_widget(username_label)
                    review_header.add_widget(rating_stars)
                    review_card.add_widget(review_header)
                    
                    # Comment
                    comment_label = Label(
                        text=review['comment'],
                        font_size='13sp',
                        color=BLACK,
                        size_hint_y=0.7,
                        halign='left',
                        valign='top',
                        text_size=(Window.width - dp(70), None)
                    )
                    review_card.add_widget(comment_label)
                    
                    content_card.add_widget(review_card)
            else:
                no_reviews = Label(
                    text='No reviews yet. Be the first to review!',
                    font_size='14sp',
                    color=BLACK,
                    size_hint_y=None,
                    height=dp(50)
                )
                content_card.add_widget(no_reviews)
            
            self.content_layout.add_widget(content_card)
            
        except Exception as e:
            error = Label(
                text=f'Error loading details:\n{str(e)}',
                color=(1, 0, 0, 1),
                font_size='14sp',
                size_hint_y=None,
                height=dp(100)
            )
            self.content_layout.add_widget(error)
    
    def show_review_form(self, instance):
        # Simple review form popup
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(10))
        
        content.add_widget(Label(text='Add Your Review', font_size='18sp', bold=True, size_hint_y=0.2))
        
        # Rating spinner
        content.add_widget(Label(text='Rating:', size_hint_y=0.15))
        rating_spinner = Spinner(
            text='5 Stars',
            values=('5 Stars', '4 Stars', '3 Stars', '2 Stars', '1 Star'),
            size_hint_y=0.15
        )
        content.add_widget(rating_spinner)
        
        # Comment
        content.add_widget(Label(text='Comment:', size_hint_y=0.15))
        comment_input = TextInput(multiline=True, size_hint_y=0.35)
        content.add_widget(comment_input)
        
        popup = Popup(title='Add Review', content=content, size_hint=(0.9, 0.7))
        popup.open()
    
    def contact_landlord(self, instance):
        if not current_user:
            Popup(title='Error', content=Label(text='Please login first'), 
                  size_hint=(0.7, 0.3)).open()
            return
        
        # Show payment modal or contact details
        Popup(title='Contact Landlord',
              content=Label(text='Admin fee payment required to access contact details'),
              size_hint=(0.8, 0.5)).open()


class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'login'
        
        main_layout = BoxLayout(orientation='vertical')
        
        # Background
        with main_layout.canvas.before:
            Color(*LIGHT_GRAY)
            self.bg = Rectangle(pos=main_layout.pos, size=main_layout.size)
        main_layout.bind(pos=lambda obj, val: setattr(self.bg, 'pos', val),
                        size=lambda obj, val: setattr(self.bg, 'size', val))
        
        # Header
        header = BoxLayout(size_hint_y=0.1, padding=dp(15))
        with header.canvas.before:
            Color(*WHITE)
            self.header_bg = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda obj, val: setattr(self.header_bg, 'pos', val),
                   size=lambda obj, val: setattr(self.header_bg, 'size', val))
        
        back_btn = Button(
            text='← Back',
            size_hint_x=0.3,
            background_color=LIGHT_GRAY,
            color=BLACK,
            font_size='14sp'
        )
        back_btn.bind(on_release=self.go_back)
        header.add_widget(back_btn)
        header.add_widget(BoxLayout())
        
        main_layout.add_widget(header)
        
        # Form container
        scroll = ScrollView(size_hint_y=0.9)
        form_container = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(30), spacing=dp(20))
        form_container.bind(minimum_height=form_container.setter('height'))
        
        # Logo
        logo = Label(
            text='[color=000000]off[/color][color=FFD700]Rez[/color]',
            markup=True,
            font_size='42sp',
            bold=True,
            size_hint_y=None,
            height=dp(80)
        )
        form_container.add_widget(logo)
        
        # Title
        title = Label(
            text='Login',
            font_size='28sp',
            bold=True,
            color=BLACK,
            size_hint_y=None,
            height=dp(50)
        )
        form_container.add_widget(title)
        
        # Card for form
        form_card = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(350), padding=dp(25), spacing=dp(20))
        with form_card.canvas.before:
            Color(*WHITE)
            form_card.bg = RoundedRectangle(pos=form_card.pos, size=form_card.size, radius=[dp(15)])
            Color(*SHADOW_COLOR)
            form_card.shadow = RoundedRectangle(
                pos=(form_card.pos[0] + dp(2), form_card.pos[1] - dp(2)),
                size=form_card.size,
                radius=[dp(15)]
            )
        form_card.bind(pos=lambda obj, val: (setattr(obj.bg, 'pos', val), setattr(obj.shadow, 'pos', (val[0] + dp(2), val[1] - dp(2)))),
                      size=lambda obj, val: (setattr(obj.bg, 'size', val), setattr(obj.shadow, 'size', val)))
        
        # Username
        form_card.add_widget(Label(
            text='Username',
            font_size='15sp',
            bold=True,
            color=BLACK,
            size_hint_y=None,
            height=dp(30),
            halign='left',
            valign='middle'
        ))
        self.username_input = TextInput(
            multiline=False,
            size_hint_y=None,
            height=dp(50),
            font_size='15sp',
            padding=[dp(15), dp(15)]
        )
        form_card.add_widget(self.username_input)
        
        # Password
        form_card.add_widget(Label(
            text='Password',
            font_size='15sp',
            bold=True,
            color=BLACK,
            size_hint_y=None,
            height=dp(30),
            halign='left',
            valign='middle'
        ))
        self.password_input = TextInput(
            password=True,
            multiline=False,
            size_hint_y=None,
            height=dp(50),
            font_size='15sp',
            padding=[dp(15), dp(15)]
        )
        form_card.add_widget(self.password_input)
        
        # Login button
        login_btn = StyledButton(
            text='Login',
            size_hint_y=None,
            height=dp(55)
        )
        login_btn.bind(on_release=self.do_login)
        form_card.add_widget(login_btn)
        
        form_container.add_widget(form_card)
        
        # Sign up link
        signup_box = BoxLayout(size_hint_y=None, height=dp(50), padding=dp(10))
        signup_label = Label(
            text="Don't have an account?",
            color=BLACK,
            size_hint_x=0.6
        )
        signup_btn = Button(
            text='Sign Up',
            size_hint_x=0.4,
            background_color=(0, 0, 0, 0),
            color=YELLOW,
            bold=True
        )
        signup_btn.bind(on_release=lambda x: setattr(self.manager, 'current', 'signup'))
        signup_box.add_widget(signup_label)
        signup_box.add_widget(signup_btn)
        form_container.add_widget(signup_box)
        
        scroll.add_widget(form_container)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def go_back(self, instance):
        self.manager.current = 'home'
    
    def do_login(self, instance):
        global current_user, session
        
        try:
            # Get CSRF token first
            csrf_response = requests.get(f'{API_BASE}/auth/current/')
            csrf_token = csrf_response.cookies.get('csrftoken', '')
            
            response = requests.post(
                f'{API_BASE}/auth/login/',
                json={
                    'username': self.username_input.text,
                    'password': self.password_input.text
                },
                headers={'X-CSRFToken': csrf_token},
                cookies={'csrftoken': csrf_token}
            )
            
            data = response.json()
            
            if 'user' in data:
                current_user = data['user']
                session.cookies.update(response.cookies)
                Popup(title='Success', content=Label(text='Login successful!'), 
                      size_hint=(0.7, 0.3)).open()
                self.manager.current = 'home'
            else:
                Popup(title='Error', content=Label(text=data.get('error', 'Login failed')), 
                      size_hint=(0.7, 0.3)).open()
        except Exception as e:
            Popup(title='Error', content=Label(text=f'Login failed: {str(e)}'), 
                  size_hint=(0.7, 0.3)).open()


class SignupScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'signup'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=10)
        
        # Header
        header = BoxLayout(size_hint_y=0.08)
        back_btn = Button(text='< Back', size_hint_x=0.3, on_release=self.go_back)
        header.add_widget(back_btn)
        layout.add_widget(header)
        
        # Logo
        logo = Label(
            text='[color=000000]off[/color][color=FFD700]Rez[/color]',
            markup=True,
            font_size='32sp',
            bold=True,
            size_hint_y=0.15
        )
        layout.add_widget(logo)
        
        # Form
        scroll = ScrollView(size_hint_y=0.67)
        form = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None, padding=10)
        form.bind(minimum_height=form.setter('height'))
        
        form.add_widget(Label(text='User Type', size_hint_y=None, height=30, color=BLACK))
        # Note: Kivy doesn't have a native dropdown, using buttons instead
        user_type_box = BoxLayout(size_hint_y=None, height=40, spacing=5)
        self.user_type_general = Button(text='General User', background_color=YELLOW)
        self.user_type_landlord = Button(text='Landlord', background_color=WHITE)
        self.selected_user_type = 'general'
        self.user_type_general.bind(on_release=self.select_user_type)
        self.user_type_landlord.bind(on_release=self.select_user_type)
        user_type_box.add_widget(self.user_type_general)
        user_type_box.add_widget(self.user_type_landlord)
        form.add_widget(user_type_box)
        
        form.add_widget(Label(text='Username', size_hint_y=None, height=30, color=BLACK))
        self.username_input = TextInput(multiline=False, size_hint_y=None, height=40)
        form.add_widget(self.username_input)
        
        form.add_widget(Label(text='Email', size_hint_y=None, height=30, color=BLACK))
        self.email_input = TextInput(multiline=False, size_hint_y=None, height=40)
        form.add_widget(self.email_input)
        
        form.add_widget(Label(text='Phone', size_hint_y=None, height=30, color=BLACK))
        self.phone_input = TextInput(multiline=False, size_hint_y=None, height=40)
        form.add_widget(self.phone_input)
        
        form.add_widget(Label(text='Password', size_hint_y=None, height=30, color=BLACK))
        self.password_input = TextInput(password=True, multiline=False, size_hint_y=None, height=40)
        form.add_widget(self.password_input)
        
        signup_btn = Button(
            text='Sign Up',
            size_hint_y=None,
            height=50,
            background_color=YELLOW,
            color=BLACK,
            bold=True
        )
        signup_btn.bind(on_release=self.do_signup)
        form.add_widget(signup_btn)
        
        scroll.add_widget(form)
        layout.add_widget(scroll)
        
        # Login link
        login_link = Button(
            text='Already have an account? Login',
            size_hint_y=0.1,
            background_color=(0, 0, 0, 0),
            color=BLACK
        )
        login_link.bind(on_release=lambda x: setattr(self.manager, 'current', 'login'))
        layout.add_widget(login_link)
        
        self.add_widget(layout)
    
    def go_back(self, instance):
        self.manager.current = 'home'
    
    def select_user_type(self, instance):
        if instance == self.user_type_general:
            self.selected_user_type = 'general'
            self.user_type_general.background_color = YELLOW
            self.user_type_landlord.background_color = WHITE
        else:
            self.selected_user_type = 'landlord'
            self.user_type_landlord.background_color = YELLOW
            self.user_type_general.background_color = WHITE
    
    def do_signup(self, instance):
        try:
            response = requests.post(
                f'{API_BASE}/auth/register/',
                json={
                    'user_type': self.selected_user_type,
                    'username': self.username_input.text,
                    'email': self.email_input.text,
                    'phone_number': self.phone_input.text,
                    'password': self.password_input.text
                }
            )
            
            data = response.json()
            
            if 'user' in data:
                Popup(title='Success', content=Label(text='Registration successful! Please login.'), 
                      size_hint=(0.7, 0.3)).open()
                self.manager.current = 'login'
            else:
                Popup(title='Error', content=Label(text=str(data)), 
                      size_hint=(0.7, 0.4)).open()
        except Exception as e:
            Popup(title='Error', content=Label(text=f'Registration failed: {str(e)}'), 
                  size_hint=(0.7, 0.3)).open()


class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'dashboard'
        
        main_layout = BoxLayout(orientation='vertical')
        
        # Background
        with main_layout.canvas.before:
            Color(*LIGHT_GRAY)
            self.bg = Rectangle(pos=main_layout.pos, size=main_layout.size)
        main_layout.bind(pos=lambda obj, val: setattr(self.bg, 'pos', val),
                        size=lambda obj, val: setattr(self.bg, 'size', val))
        
        # Header
        header = BoxLayout(size_hint_y=0.1, padding=dp(15))
        with header.canvas.before:
            Color(*WHITE)
            self.header_bg = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda obj, val: setattr(self.header_bg, 'pos', val),
                   size=lambda obj, val: setattr(self.header_bg, 'size', val))
        
        back_btn = Button(
            text='← Back',
            size_hint_x=0.3,
            background_color=LIGHT_GRAY,
            color=BLACK,
            font_size='14sp'
        )
        back_btn.bind(on_release=lambda x: setattr(self.manager, 'current', 'home'))
        header.add_widget(back_btn)
        
        title = Label(
            text='Dashboard',
            font_size='18sp',
            bold=True,
            color=BLACK
        )
        header.add_widget(title)
        
        main_layout.add_widget(header)
        
        # Content scroll
        self.scroll = ScrollView()
        self.content = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(20), spacing=dp(20))
        self.content.bind(minimum_height=self.content.setter('height'))
        self.scroll.add_widget(self.content)
        main_layout.add_widget(self.scroll)
        
        self.add_widget(main_layout)
    
    def on_enter(self):
        self.content.clear_widgets()
        if current_user:
            # User info card
            user_card = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(150), padding=dp(20), spacing=dp(10))
            with user_card.canvas.before:
                Color(*WHITE)
                user_card.bg = RoundedRectangle(pos=user_card.pos, size=user_card.size, radius=[dp(15)])
            user_card.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                          size=lambda obj, val: setattr(obj.bg, 'size', val))
            
            welcome = Label(
                text=f"Welcome, {current_user.get('username', 'User')}!",
                font_size='20sp',
                bold=True,
                color=BLACK,
                size_hint_y=0.4
            )
            user_card.add_widget(welcome)
            
            user_type = Label(
                text=f"Account Type: {current_user.get('user_type', 'N/A').title()}",
                font_size='15sp',
                color=BLACK,
                size_hint_y=0.3
            )
            user_card.add_widget(user_type)
            
            email = Label(
                text=f"Email: {current_user.get('email', 'N/A')}",
                font_size='14sp',
                color=BLACK,
                size_hint_y=0.3
            )
            user_card.add_widget(email)
            
            self.content.add_widget(user_card)
            
            if current_user.get('user_type') == 'landlord':
                # Landlord Dashboard
                section_title = Label(
                    text='Landlord Dashboard',
                    font_size='22sp',
                    bold=True,
                    color=BLACK,
                    size_hint_y=None,
                    height=dp(50)
                )
                self.content.add_widget(section_title)
                
                # Add property button
                add_btn = StyledButton(
                    text='+ Add New Property',
                    size_hint_y=None,
                    height=dp(60)
                )
                self.content.add_widget(add_btn)
                
                # Properties section
                props_title = Label(
                    text='My Properties',
                    font_size='18sp',
                    bold=True,
                    color=BLACK,
                    size_hint_y=None,
                    height=dp(50)
                )
                self.content.add_widget(props_title)
                
                # Placeholder for properties
                props_card = BoxLayout(size_hint_y=None, height=dp(100), padding=dp(20))
                with props_card.canvas.before:
                    Color(*WHITE)
                    props_card.bg = RoundedRectangle(pos=props_card.pos, size=props_card.size, radius=[dp(15)])
                props_card.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                              size=lambda obj, val: setattr(obj.bg, 'size', val))
                
                props_label = Label(
                    text='No properties yet.\nAdd your first property to get started!',
                    font_size='14sp',
                    color=BLACK
                )
                props_card.add_widget(props_label)
                self.content.add_widget(props_card)
                
            else:
                # User Dashboard
                section_title = Label(
                    text='User Dashboard',
                    font_size='22sp',
                    bold=True,
                    color=BLACK,
                    size_hint_y=None,
                    height=dp(50)
                )
                self.content.add_widget(section_title)
                
                # Admin Fee Status Card
                fee_card = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(20), spacing=dp(10))
                fee_card.bind(minimum_height=fee_card.setter('height'))
                
                with fee_card.canvas.before:
                    Color(*WHITE)
                    fee_card.bg = RoundedRectangle(pos=fee_card.pos, size=fee_card.size, radius=[dp(15)])
                fee_card.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                            size=lambda obj, val: setattr(obj.bg, 'size', val))
                
                fee_title = Label(
                    text='Admin Fee Status',
                    font_size='18sp',
                    bold=True,
                    color=BLACK,
                    size_hint_y=None,
                    height=dp(40)
                )
                fee_card.add_widget(fee_title)
                
                # Fetch payment status
                try:
                    response = requests.get(f'{API_BASE}/payments/status/', cookies=session.cookies, timeout=2)
                    if response.ok:
                        status_data = response.json()
                        status_text = 'Paid' if status_data.get('admin_fee_paid') else 'Not Paid'
                        status_color = (0, 0.7, 0, 1) if status_data.get('admin_fee_paid') else (0.8, 0, 0, 1)
                        
                        status_label = Label(
                            text=f"Status: {status_text}",
                            font_size='15sp',
                            color=status_color,
                            size_hint_y=None,
                            height=dp(30)
                        )
                        fee_card.add_widget(status_label)
                        
                        if status_data.get('university'):
                            uni_label = Label(
                                text=f"University: {status_data['university']}",
                                font_size='14sp',
                                color=BLACK,
                                size_hint_y=None,
                                height=dp(30)
                            )
                            fee_card.add_widget(uni_label)
                        
                        if status_data.get('admin_fee_paid'):
                            contacts_label = Label(
                                text=f"Remaining Contacts: {status_data.get('remaining_contacts', 0)}",
                                font_size='14sp',
                                color=BLACK,
                                size_hint_y=None,
                                height=dp(30)
                            )
                            fee_card.add_widget(contacts_label)
                    else:
                        fee_card.add_widget(Label(text='Loading...', color=BLACK))
                except:
                    fee_card.add_widget(Label(text='Unable to load payment status', color=BLACK))
                
                self.content.add_widget(fee_card)
                
                # Payment History
                history_title = Label(
                    text='Payment History',
                    font_size='18sp',
                    bold=True,
                    color=BLACK,
                    size_hint_y=None,
                    height=dp(50)
                )
                self.content.add_widget(history_title)
                
                history_card = BoxLayout(size_hint_y=None, height=dp(100), padding=dp(20))
                with history_card.canvas.before:
                    Color(*WHITE)
                    history_card.bg = RoundedRectangle(pos=history_card.pos, size=history_card.size, radius=[dp(15)])
                history_card.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                                size=lambda obj, val: setattr(obj.bg, 'size', val))
                
                history_label = Label(
                    text='No payment history',
                    font_size='14sp',
                    color=BLACK
                )
                history_card.add_widget(history_label)
                self.content.add_widget(history_card)
        else:
            error_label = Label(
                text='Please login first',
                font_size='18sp',
                color=(0.8, 0, 0, 1),
                size_hint_y=None,
                height=dp(100)
            )
            self.content.add_widget(error_label)


class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'profile'
        
        self.layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Header
        header = BoxLayout(size_hint_y=0.1)
        back_btn = Button(text='< Back', size_hint_x=0.3, on_release=lambda x: setattr(self.manager, 'current', 'home'))
        title = Label(text='Profile', font_size='20sp', bold=True)
        header.add_widget(back_btn)
        header.add_widget(title)
        self.layout.add_widget(header)
        
        # Content
        self.content = BoxLayout(orientation='vertical', spacing=10, padding=20)
        self.layout.add_widget(self.content)
        
        self.add_widget(self.layout)
    
    def on_enter(self):
        self.content.clear_widgets()
        if current_user:
            profile_info = f"Username: {current_user.get('username', 'N/A')}\n"
            profile_info += f"Email: {current_user.get('email', 'N/A')}\n"
            profile_info += f"User Type: {current_user.get('user_type', 'N/A')}\n"
            profile_info += f"Phone: {current_user.get('phone_number', 'N/A')}"
            
            self.content.add_widget(Label(text=profile_info, color=BLACK))
        else:
            self.content.add_widget(Label(text='Please login first', color=(1, 0, 0, 1)))


class AboutScreen(Screen):
    """About Us page matching website"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'about'
        
        main_layout = BoxLayout(orientation='vertical')
        
        # Background
        with main_layout.canvas.before:
            Color(*LIGHT_GRAY)
            self.bg = Rectangle(pos=main_layout.pos, size=main_layout.size)
        main_layout.bind(pos=lambda obj, val: setattr(self.bg, 'pos', val),
                        size=lambda obj, val: setattr(self.bg, 'size', val))
        
        # Header
        header = BoxLayout(size_hint_y=0.1, padding=dp(15))
        with header.canvas.before:
            Color(*WHITE)
            self.header_bg = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda obj, val: setattr(self.header_bg, 'pos', val),
                   size=lambda obj, val: setattr(self.header_bg, 'size', val))
        
        back_btn = Button(
            text='← Back',
            size_hint_x=0.3,
            background_color=LIGHT_GRAY,
            color=BLACK,
            font_size='14sp'
        )
        back_btn.bind(on_release=lambda x: setattr(self.manager, 'current', 'home'))
        header.add_widget(back_btn)
        header.add_widget(BoxLayout())
        
        main_layout.add_widget(header)
        
        # Content
        scroll = ScrollView()
        content = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(30), spacing=dp(20))
        content.bind(minimum_height=content.setter('height'))
        
        # Title
        title = Label(
            text='About offRez',
            font_size='28sp',
            bold=True,
            color=BLACK,
            size_hint_y=None,
            height=dp(60)
        )
        content.add_widget(title)
        
        # Description
        desc_text = 'offRez is your premier accommodation platform connecting students, renters, and property owners.\n\nWe provide a comprehensive solution for finding:'
        desc = Label(
            text=desc_text,
            font_size='15sp',
            color=BLACK,
            size_hint_y=None,
            text_size=(Window.width - dp(60), None),
            halign='left',
            valign='top'
        )
        desc.bind(texture_size=lambda obj, val: setattr(obj, 'height', val[1] + dp(20)))
        content.add_widget(desc)
        
        # Services list
        services = [
            'Student Accommodation',
            'Long-term Rentals',
            'Short-term Stays',
            'Real Estate',
            'Resorts',
            'Commercial Spaces'
        ]
        
        for service in services:
            service_label = Label(
                text=f'• {service}',
                font_size='15sp',
                color=BLACK,
                size_hint_y=None,
                height=dp(35),
                halign='left',
                valign='middle',
                text_size=(Window.width - dp(80), None)
            )
            content.add_widget(service_label)
        
        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)


class ContactScreen(Screen):
    """Contact Us page matching website"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'contact'
        
        main_layout = BoxLayout(orientation='vertical')
        
        # Background
        with main_layout.canvas.before:
            Color(*LIGHT_GRAY)
            self.bg = Rectangle(pos=main_layout.pos, size=main_layout.size)
        main_layout.bind(pos=lambda obj, val: setattr(self.bg, 'pos', val),
                        size=lambda obj, val: setattr(self.bg, 'size', val))
        
        # Header
        header = BoxLayout(size_hint_y=0.1, padding=dp(15))
        with header.canvas.before:
            Color(*WHITE)
            self.header_bg = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda obj, val: setattr(self.header_bg, 'pos', val),
                   size=lambda obj, val: setattr(self.header_bg, 'size', val))
        
        back_btn = Button(
            text='← Back',
            size_hint_x=0.3,
            background_color=LIGHT_GRAY,
            color=BLACK,
            font_size='14sp'
        )
        back_btn.bind(on_release=lambda x: setattr(self.manager, 'current', 'home'))
        header.add_widget(back_btn)
        header.add_widget(BoxLayout())
        
        main_layout.add_widget(header)
        
        # Content
        scroll = ScrollView()
        content = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(30), spacing=dp(25))
        content.bind(minimum_height=content.setter('height'))
        
        # Title
        title = Label(
            text='Contact Us',
            font_size='28sp',
            bold=True,
            color=BLACK,
            size_hint_y=None,
            height=dp(60)
        )
        content.add_widget(title)
        
        # Contact info card
        info_card = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(25), spacing=dp(15))
        info_card.bind(minimum_height=info_card.setter('height'))
        
        with info_card.canvas.before:
            Color(*WHITE)
            info_card.bg = RoundedRectangle(pos=info_card.pos, size=info_card.size, radius=[dp(15)])
        info_card.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                      size=lambda obj, val: setattr(obj.bg, 'size', val))
        
        # Email
        email_label = Label(
            text='Email: info@offrez.com',
            font_size='16sp',
            color=BLACK,
            size_hint_y=None,
            height=dp(35),
            halign='left',
            valign='middle'
        )
        email_label.bind(size=email_label.setter('text_size'))
        info_card.add_widget(email_label)
        
        # Phone
        phone_label = Label(
            text='Phone: 0781196541',
            font_size='16sp',
            color=BLACK,
            size_hint_y=None,
            height=dp(35),
            halign='left',
            valign='middle'
        )
        phone_label.bind(size=phone_label.setter('text_size'))
        info_card.add_widget(phone_label)
        
        # Address
        address_label = Label(
            text='Address: Zimbabwe',
            font_size='16sp',
            color=BLACK,
            size_hint_y=None,
            height=dp(35),
            halign='left',
            valign='middle'
        )
        address_label.bind(size=address_label.setter('text_size'))
        info_card.add_widget(address_label)
        
        content.add_widget(info_card)
        
        # Message form title
        form_title = Label(
            text='Send us a message',
            font_size='20sp',
            bold=True,
            color=BLACK,
            size_hint_y=None,
            height=dp(50)
        )
        content.add_widget(form_title)
        
        # Form card
        form_card = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(25), spacing=dp(15))
        form_card.bind(minimum_height=form_card.setter('height'))
        
        with form_card.canvas.before:
            Color(*WHITE)
            form_card.bg = RoundedRectangle(pos=form_card.pos, size=form_card.size, radius=[dp(15)])
        form_card.bind(pos=lambda obj, val: setattr(obj.bg, 'pos', val),
                      size=lambda obj, val: setattr(obj.bg, 'size', val))
        
        # Name input
        name_input = TextInput(
            hint_text='Your Name',
            multiline=False,
            size_hint_y=None,
            height=dp(50),
            font_size='15sp',
            padding=[dp(15), dp(15)]
        )
        form_card.add_widget(name_input)
        
        # Email input
        email_input = TextInput(
            hint_text='Your Email',
            multiline=False,
            size_hint_y=None,
            height=dp(50),
            font_size='15sp',
            padding=[dp(15), dp(15)]
        )
        form_card.add_widget(email_input)
        
        # Message input
        message_input = TextInput(
            hint_text='Your Message',
            multiline=True,
            size_hint_y=None,
            height=dp(120),
            font_size='15sp',
            padding=[dp(15), dp(15)]
        )
        form_card.add_widget(message_input)
        
        # Send button
        send_btn = StyledButton(
            text='Send Message',
            size_hint_y=None,
            height=dp(55)
        )
        form_card.add_widget(send_btn)
        
        content.add_widget(form_card)
        
        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)


class OffRezApp(App):
    def build(self):
        # Set app title and window properties
        self.title = 'offRez - Accommodation Platform'
        Window.clearcolor = LIGHT_GRAY
        
        # Set default window size for desktop testing
        if Window.width > 800:
            Window.size = (400, 700)
        
        # Create screen manager with slide transition
        sm = ScreenManager(transition=SlideTransition(duration=0.2))
        sm.add_widget(HomeScreen())
        sm.add_widget(UniversitiesScreen())
        sm.add_widget(CitiesScreen())
        sm.add_widget(AccommodationsScreen())
        sm.add_widget(DetailScreen())
        sm.add_widget(LoginScreen())
        sm.add_widget(SignupScreen())
        sm.add_widget(DashboardScreen())
        sm.add_widget(ProfileScreen())
        sm.add_widget(AboutScreen())
        sm.add_widget(ContactScreen())
        
        return sm
    
    def on_start(self):
        """Check authentication on app start"""
        try:
            response = requests.get(f'{API_BASE}/auth/current/', timeout=2)
            if response.ok:
                global current_user
                current_user = response.json()
                print(f"User logged in: {current_user.get('username')}")
        except:
            print("No active session")


if __name__ == '__main__':
    OffRezApp().run()
