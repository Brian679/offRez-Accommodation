# offRez Accommodation Platform - Project Rules

## Project Overview
offRez is a comprehensive accommodation platform with Django backend, responsive web frontend (HTML/Bootstrap/JS), and Kivy mobile application. All components share the same backend database.

## CRITICAL: Mobile App Must Match Website Exactly
The mobile app design must be nearly identical to the web app (99%+ similarity). Every screen, card, button, and layout element should replicate the web design as closely as possible while optimizing for touch interactions.

## Color Scheme (STRICT - ONLY 4 COLORS)
**ONLY use these 4 colors throughout the application:**
- **Black (#000000 / RGB 0,0,0,1)**: ALL text, headers, titles, body text
- **Yellow (#FFD700 / RGB 1,0.84,0,1)**: Primary buttons, badges, price displays, logo "Rez", rating stars
- **White (#FFFFFF / RGB 1,1,1,1)**: Cards, backgrounds, form fields
- **Blue (#2196F3 / RGB 0.13,0.59,0.95,1)**: ONLY for Overnight filter badge
- **Light Gray (#F8F9FA / RGB 0.97,0.97,0.97,1)**: Page backgrounds ONLY (never for text)

**NEVER use:**
- Gray text colors (use BLACK instead)
- Dark gray, medium gray, or any shade of gray for text
- Orange (except yellow for stars is acceptable)
- Any other colors

**Logo**: "off" in BLACK + "Rez" in YELLOW

## Design Principles
1. **Exact Similarity**: Mobile app must match web app design exactly (not just similar)
2. **Card-based layouts**: Use rounded corners (15dp/15px) with shadow effects matching web
3. **Typography hierarchy**: Match web sizes exactly (Logo: 28-42sp, Titles: 20-28sp, Body: 14-15sp)
4. **Spacing**: Identical padding (15-25dp) and margins as web
5. **Touch-friendly**: Minimum 48dp touch targets for mobile
6. **Image overlays**: Service cards should use image backgrounds with gradient overlays (like web)

## Web Frontend Architecture (IMPORTANT)

### URL Structure (NOT Single Page Application)
The website should use proper Django URLs for different pages:
- `/` - Home page
- `/login/` - Login page
- `/signup/` - Signup page
- `/dashboard/` - Dashboard page
- `/profile/` - User profile page
- `/about/` - About us page
- `/contact/` - Contact us page
- `/accommodations/student/` - Student accommodations
- `/accommodations/long-term/` - Long-term accommodations
- `/accommodations/short-term/` - Short-term accommodations
- `/accommodations/real-estate/` - Real estate
- `/accommodations/resorts/` - Resorts
- `/accommodations/shops/` - Shops to rent
- `/universities/` - Universities list
- `/cities/` - Cities list
- `/accommodation/<id>/` - Accommodation detail page

### Template Structure
- Each page should have its own Django template
- Templates should extend a base template
- Use Django template inheritance
- Include common navbar and footer in base template
- Each template renders server-side with Django context

### NOT Single Page Application
- Do NOT use JavaScript to switch between pages
- Use proper Django views and URLs
- Each page is a separate HTML template
- Navigation uses regular links (not JavaScript)
- Use Django's templating system for rendering

## Mobile App Specific (Kivy)

### Critical Design Requirements
- Service cards on home page: Image backgrounds with gradient overlays (matching web exactly)
- All cards: White background with rounded corners (15dp) and shadows
- Headers: White background with shadow, back button on left
- Filter bar: Fixed at bottom, 10% height, horizontal scroll, matching web colors
- Text colors: BLACK for all text (no gray shades)
- Buttons: YELLOW background with BLACK text (primary), BLUE background with WHITE text (secondary)

### Navigation Structure
- **Options Icon (⚙)**: Top right corner, shows popup with:
  - About Us
  - Contact Us
  - Dashboard
  - Profile
  - Login
  - Sign Up
  
This replaces the traditional menu and matches web navbar functionality.

### Screen Requirements
All screens must include:
1. White header with back button (left) and title (center) or logo
2. Light gray background for content area
3. Card-based content with white backgrounds and shadows
4. Proper spacing matching web (15-25dp padding)
5. Text in BLACK (never gray)

### Key Screens (Must Match Web Exactly)

1. **Home Screen**:
   - White header with offRez logo (off=black, Rez=yellow) + ⚙ icon
   - Large centered logo and tagline
   - 2-column grid of service cards
   - Service cards with image backgrounds + gradient overlay + white title text
   - Light gray page background

2. **Universities/Cities List**:
   - White header with back button + title
   - White list cards with shadows
   - Card content: Bold title, location with icon, admin fee in yellow (right-aligned)
   - Light gray background
   - Proper spacing between cards

3. **Accommodations List**:
   - White header with back button + title
   - Search bar with icon button (yellow)
   - Accommodation cards: Full-width image at top, white card below with details
   - Rating stars in YELLOW
   - Price in YELLOW (large, bold)
   - Badges: YELLOW background with BLACK text
   - Filter bar fixed at bottom (10% height)
   - Filter buttons: YELLOW (gender/room), BLUE (overnight only)

4. **Accommodation Details**:
   - Full-width image at top (300dp height)
   - White content card with rounded top corners
   - Title: Bold BLACK (22sp)
   - Rating: YELLOW stars + review count
   - Price: Large YELLOW (24sp)
   - Description: BLACK text
   - Property details: 2x2 grid with light gray boxes
   - Badges: YELLOW (gender/room), BLUE (overnight)
   - **Amenities section**: Bullet list, BLACK text, shown if available
   - Contact button: YELLOW background, BLACK text, full width
   - Map placeholder: Light gray card
   - Reviews: White cards with username bold, stars YELLOW, comment BLACK

5. **Dashboard**:
   - White header with back button + "Dashboard" title
   - Welcome card: White with shadow, user info in BLACK
   - **Landlord view**: Add property button (YELLOW), Properties section with cards
   - **User view**: Admin fee status card (with real data), Payment history card
   - All cards: White background with shadows
   - Light gray page background

6. **About Us**:
   - White header with back button
   - Title: "About offRez" in BLACK (28sp)
   - Description text: BLACK
   - Services list: Bullet points in BLACK
   - White content area with proper padding
   - Light gray background

7. **Contact Us**:
   - White header with back button
   - Title: "Contact Us" in BLACK (28sp)
   - Contact info card: White with shadow
     * Email: info@offrez.com
     * Phone: 0781196541
     * Address: Zimbabwe
   - Message form card: White with shadow
     * Name input field
     * Email input field
     * Message textarea
     * Send button (YELLOW background, BLACK text)
   - Light gray background

8. **Login/Signup**:
   - White header with back button
   - Large offRez logo (off=black, Rez=yellow)
   - Page title in BLACK
   - White form card with shadow
   - Input fields: White with padding
   - Labels: BLACK, above fields
   - Submit button: YELLOW background, BLACK text, full width
   - Alternate action link at bottom
   - Light gray background

## Backend (Django)

### Models
- **User**: Custom user with user_type (general/landlord), admin_fee tracking
- **University**: name, city, admin_fee_per_head
- **City**: name, country
- **Accommodation**: All property types with location, pricing, contact details, amenities
- **Review**: User ratings (1-5 stars) and comments
- **AdminFeePayment**: Payment tracking with approval workflow
- **Amenity**: Amenities (WiFi, Parking, etc.)

### Views Structure
Each page should have its own view function or class-based view:
- `home_view` - Renders home page
- `login_view` - Handles login page and form
- `signup_view` - Handles signup page and form
- `dashboard_view` - User/landlord dashboard
- `profile_view` - User profile
- `about_view` - About us page
- `contact_view` - Contact us page
- `accommodations_list_view` - Lists accommodations by type
- `accommodation_detail_view` - Shows accommodation details
- `universities_list_view` - Lists universities
- `cities_list_view` - Lists cities

### API Endpoints Pattern (for AJAX/Mobile)
- Authentication: `/api/auth/` (register, login, logout, current)
- Resources: `/api/accommodations/`, `/api/universities/`, `/api/cities/`
- Payments: `/api/payments/` (submit, status)
- Reviews: `/api/reviews/`

### API Response Format
Accommodations detail API must include:
- `amenities`: Array of amenity names (e.g., ["WiFi", "Parking", "Security"])
- `contact_details`: Object with contact info (only after payment)
- `images`: Array of image objects
- `reviews`: Array of review objects

### Admin Features
- Approve/reject properties before listing
- Approve/reject admin fee payments
- Manage universities and cities
- Moderate reviews

## Web Frontend (HTML/Bootstrap/Django Templates)

### Design Pattern
- Multi-page application with Django templates
- Bootstrap 5 for responsive design
- Vanilla JavaScript for interactions (no frameworks)
- Service cards with image backgrounds + gradient overlays
- Filter bar fixed at bottom (10% height, 100% width)
- Same color scheme as mobile (4 colors only)

### Template Inheritance
```
base.html (navbar, footer, common styles)
├── home.html
├── login.html
├── signup.html
├── dashboard.html
├── profile.html
├── about.html
├── contact.html
├── universities_list.html
├── cities_list.html
├── accommodations_list.html
└── accommodation_detail.html
```

### Card Styles
- Border radius: 15px
- Box shadow: 0 10px 25px rgba(0,0,0,0.15) on hover
- Transition: transform 0.3s, box-shadow 0.3s
- Hover effect: translateY(-5px)

### Service Cards
- Height: 200px
- Background: Image with cover
- Overlay: Gradient from bottom (rgba(0,0,0,0.8) to transparent)
- Title: White text, bold, positioned at bottom

## Key Features

### Admin Fee System
- Per-student calculation (multiply students × fee_per_head)
- Valid for 3 contact accesses per university
- Different fees per university
- Payment via Ecocash: 0781196541 (Brian Chinyanga)
- Admin approval required
- Payment confirmation message submission
- Auto-decrement remaining contacts on access

### Filter System
- Position: Bottom of listings page (fixed)
- Height: 10% of viewport
- Width: 100%
- Buttons: Boys Only, Girls Only, All, Mixed Gender, Single Room, 2 Sharing, Overnight
- Colors: YELLOW for gender and room type, BLUE for overnight only
- Horizontal scroll for overflow
- Font size: 12sp/12px

### Search Functionality
- Top of accommodation listings
- Search input + icon button (YELLOW)
- Filters by title, description, address
- Real-time search

### Amenities Display
- Must be shown on accommodation detail page
- Display format: Bullet list (• Amenity name)
- Position: After property badges, before contact button
- Text color: BLACK
- Only show section if amenities exist
- Section title: "Amenities" (18sp, bold, BLACK)

## File Structure
```
/accommodations/ - Property models and APIs
/users/ - Authentication and user management
/payments/ - Payment processing
/templates/ - Web frontend templates
  /base.html - Base template with navbar
  /home.html - Home page
  /login.html - Login page
  /signup.html - Signup page
  /dashboard.html - Dashboard
  /about.html - About page
  /contact.html - Contact page
  /accommodations_list.html - List view
  /accommodation_detail.html - Detail view
/mobile_app/ - Kivy mobile app (main.py)
/static/ - Static assets (CSS, JS, images)
/media/ - User uploads
/.memex/ - Project context and rules
```

## Testing Requirements
- Always test with backend running first (./start.ps1)
- Sample data auto-populated (admin/admin123, landlord1/landlord123)
- Test both web (http://127.0.0.1:8000) and mobile side-by-side
- Compare designs visually to ensure 99%+ match
- Verify only 4 colors are used
- Check amenities display on detail pages
- Test URL navigation (not SPA)

## Common Patterns

### Django URL Pattern
```python
urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    # etc.
]
```

### Kivy Widget Creation
```python
# Card with shadow (matching web)
card = BoxLayout(...)
with card.canvas.before:
    Color(*WHITE)
    card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(15)])
    Color(*SHADOW_COLOR)
    card.shadow = RoundedRectangle(
        pos=(card.pos[0] + dp(2), card.pos[1] - dp(2)),
        size=card.size,
        radius=[dp(15)]
    )
card.bind(pos=update_method, size=update_method)
```

### Color Usage (STRICT)
- Text: BLACK (never gray)
- Buttons (primary): YELLOW background, BLACK text
- Buttons (secondary overnight): BLUE background, WHITE text
- Cards: WHITE background
- Page background: LIGHT_GRAY only
- Price: YELLOW (large, bold)
- Rating stars: YELLOW
- Badges: YELLOW background with BLACK text (except overnight = BLUE with WHITE text)

### Service Card Pattern (Home Page)
```python
# Must use image background like web (not icon)
# Gradient overlay from bottom
# White title text at bottom
```

## Deployment Notes
- Backend: Django with SQLite (dev), PostgreSQL (prod)
- Mobile: Build with buildozer (Android) or kivy-ios (iOS)
- Web: Serve with Django development server (dev), Gunicorn/nginx (prod)
- Media files: Cloud storage (AWS S3) for production
- Payment: Integrate Ecocash API for production

## Important Constraints
1. Mobile app MUST match web app design exactly (99%+ similarity)
2. Web app uses proper URLs (NOT Single Page Application)
3. Only use 4 specified colors (Black, Yellow, White, Blue + Light Gray for backgrounds)
4. ALL text must be BLACK (no gray text colors)
5. Filter bar must be at bottom, 10% height, horizontal scroll
6. Admin approval required before properties are visible
7. Contact details only accessible after admin fee payment
8. All user passwords must be hashed (Django default)
9. CORS enabled for API access from mobile
10. Amenities must be displayed on accommodation detail pages
11. Service cards must use image backgrounds with overlays (like web)
12. Options icon (⚙) for mobile navigation, navbar for web
13. Dashboard must match web design with card-based layout
14. Each page has its own URL and Django view

## Design Similarity Checklist
When implementing/reviewing mobile app:
- [ ] Service cards use image backgrounds + gradient overlays
- [ ] All text is BLACK (no gray shades)
- [ ] Buttons are YELLOW with BLACK text
- [ ] Cards have white background + rounded corners + shadows
- [ ] Filter bar at bottom with correct colors
- [ ] Headers match web (white with shadow)
- [ ] Spacing matches web (15-25dp padding)
- [ ] About page matches web content
- [ ] Contact page matches web layout
- [ ] Dashboard matches web card layout
- [ ] Amenities displayed on detail page
- [ ] Only 4 colors used throughout

When implementing/reviewing web app:
- [ ] Use proper Django URLs (not SPA)
- [ ] Each page has its own template
- [ ] Templates extend base.html
- [ ] Navbar shows on all pages
- [ ] Use server-side rendering
- [ ] Navigation uses regular links
- [ ] Forms submit to Django views

## Success Metrics
- Mobile design similarity to web: 99%+
- Color palette compliance: 100% (only 4 colors)
- Feature parity: 100% (all web features in mobile)
- User experience consistency: Same workflow across platforms
- URL structure: Proper Django URLs for all pages