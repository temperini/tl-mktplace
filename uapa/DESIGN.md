---

name: Tech Lemonade

colors:

  surface: '#131313'

  surface-dim: '#131313'

  surface-bright: '#3a3939'

  surface-container-lowest: '#0e0e0e'

  surface-container-low: '#1c1b1b'

  surface-container: '#201f1f'

  surface-container-high: '#2a2a2a'

  surface-container-highest: '#353534'

  on-surface: '#e5e2e1'

  on-surface-variant: '#b9ccb0'

  inverse-surface: '#e5e2e1'

  inverse-on-surface: '#313030'

  outline: '#84967c'

  outline-variant: '#3b4b35'

  surface-tint: '#00e60c'

  primary: '#eaffde'

  on-primary: '#003a00'

  primary-container: '#00ff10'

  on-primary-container: '#007102'

  inverse-primary: '#006e02'

  secondary: '#8cd7a0'

  on-secondary: '#00391b'

  secondary-container: '#01572d'

  on-secondary-container: '#82cc96'

  tertiary: '#fffadc'

  on-tertiary: '#353200'

  tertiary-container: '#ede100'

  on-tertiary-container: '#686300'

  error: '#ffb4ab'

  on-error: '#690005'

  error-container: '#93000a'

  on-error-container: '#ffdad6'

  primary-fixed: '#77ff62'

  primary-fixed-dim: '#00e60c'

  on-primary-fixed: '#002200'

  on-primary-fixed-variant: '#005301'

  secondary-fixed: '#a8f4bb'

  secondary-fixed-dim: '#8cd7a0'

  on-secondary-fixed: '#00210e'

  on-secondary-fixed-variant: '#00522a'

  tertiary-fixed: '#f3e700'

  tertiary-fixed-dim: '#d5ca00'

  on-tertiary-fixed: '#1e1c00'

  on-tertiary-fixed-variant: '#4d4800'

  background: '#131313'

  on-background: '#e5e2e1'

  surface-variant: '#353534'

  green-lemonade: '#00FF10'

  green-pact: '#00572D'

  yellow-musk: '#FFF200'

  darker-shot: '#111111'

  surface-subtle: '#F4F7F4'

  border-muted: '#B8CABC'

  text-muted: '#456050'

typography:

  display-xl:

    fontFamily: Montserrat

    fontSize: 3.5rem

    fontWeight: '800'

    lineHeight: '1.1'

    letterSpacing: -0.04em

  display-xl-mobile:

    fontFamily: Montserrat

    fontSize: 2.5rem

    fontWeight: '800'

    lineHeight: '1.1'

    letterSpacing: -0.02em

  headline-lg:

    fontFamily: Montserrat

    fontSize: 2.5rem

    fontWeight: '700'

    lineHeight: '1.2'

    letterSpacing: -0.02em

  headline-md:

    fontFamily: Montserrat

    fontSize: 1.5rem

    fontWeight: '700'

    lineHeight: '1.2'

  body-lg:

    fontFamily: Inter

    fontSize: 1.125rem

    fontWeight: '400'

    lineHeight: '1.6'

  body-md:

    fontFamily: Inter

    fontSize: 1rem

    fontWeight: '400'

    lineHeight: '1.5'

  label-caps:

    fontFamily: Montserrat

    fontSize: 0.75rem

    fontWeight: '700'

    lineHeight: '1.2'

    letterSpacing: 0.08em

  label-sm:

    fontFamily: Montserrat

    fontSize: 0.75rem

    fontWeight: '600'

    lineHeight: '1.2'

rounded:

  sm: 0.25rem

  DEFAULT: 0.5rem

  md: 0.75rem

  lg: 1rem

  xl: 1.5rem

  full: 9999px

spacing:

  unit: 4px

  gutter: 16px

  margin-mobile: 20px

  margin-desktop: 48px

  max-width: 1200px

---



## Brand & Style



This design system is built for an accelerator that prioritizes a **People, Data & AI-First** approach. The brand personality is energetic, futuristic, and human. It moves away from cold, corporate aesthetics toward a high-contrast, objective visual language that translates technology into practical, high-impact results.



The visual style is **High-Contrast / Bold Modern**. It leverages large areas of deep dark backgrounds to allow vibrant neon greens and clinical yellows to pop, creating a sense of digital "energy." The layout is spacious and objective, emphasizing clear data and human-centric narratives. It avoids "hype" in favor of structured, professional, and trustworthy information architecture.



## Colors



The palette is rooted in a "Dark Mode First" philosophy to maximize the vibrancy of the brand colors. 



- **Primary (Green-Lemonade):** The core "Action" color. Used for primary buttons, success states, and key data points. Always use dark text over this color to maintain accessibility.

- **Secondary (Green-Pact):** The "Trust" color. Used for navigation bars, secondary actions, and supporting backgrounds. 

- **Tertiary (Yellow-Musk):** The "Attention" color. Reserved for focus states, highlights, and critical interaction points. 

- **Neutral (Darker-Shot):** The primary canvas. It provides a premium, high-tech foundation for all components.



**Constraint:** Do not use primary green for long-form body text on light surfaces; use secondary green or dark neutrals instead to ensure legibility.



## Typography



The typography system balances the geometric, bold impact of **Montserrat** for headings with the utilitarian legibility of **Inter** for data and body content.



- **Headings:** Use Montserrat in heavy weights (700-800). Keep titles assertive and concise. Avoid all-caps for long titles to maintain a human tone.

- **Body:** Use Inter for all continuous text and interface data. It ensures maximum readability, especially when dealing with complex AI or data concepts.

- **Labels & CTAs:** Use Montserrat with increased letter spacing and uppercase styling for small UI labels to create a "technical" and organized feel.



## Layout & Spacing



The layout follows a **Fluid Grid** model with high-density vertical rhythms based on a 4px unit.



- **Desktop:** A 12-column grid with a maximum content width of 1200px. Use 48px side margins to provide a spacious, "executive" feel.

- **Mobile:** A single-column flow with 20px side margins.

- **Composition:** Create rhythm by alternating large `Darker-Shot` blocks with `Surface` (white) blocks. This "section-striping" helps categorize different types of information (e.g., Hero vs. Case Study).

- **Density:** Maintain "generous breathing room" (respiro). Content should never feel cramped; use white space to direct the user's eye toward key data points and primary CTAs.



## Elevation & Depth



This design system avoids heavy, traditional shadows in favor of **Tonal Layers** and **Bold Outlines**.



- **Tonal Separation:** Depth is primarily communicated through color shifts (e.g., a card using a slightly lighter neutral than the background).

- **Borders:** Use 1px solid borders in `border-muted` or `primary` to define containers. This reinforces the "objective" and "structured" brand personality.

- **Shadows:** If depth is absolutely required for interaction (e.g., a hovering card), use a very soft, diffused shadow with a hint of the `secondary` green color in the tint.

- **No Glassmorphism:** Avoid backdrop blurs or neon glows that interfere with the crispness of data and typography.



## Shapes



The shape language is "Amicable Geometric." It uses distinct roundedness levels to categorize UI hierarchy:



- **Cards & Containers:** Use `rounded-lg` (1rem) for a modern, approachable container feel.

- **Inputs & Form Fields:** Use `rounded-sm` (0.25rem) to maintain a sense of precision and structure.

- **Interactive Elements:** Use `pill-shaped` (full radius) for buttons, tags, and chips. This makes touch targets feel friendly and distinct from structural containers.



## Components



### Buttons

- **Primary:** Background `Green-Lemonade`, text `Darker-Shot`, pill-shaped. This represents the "Action" energy. Only one primary CTA should exist per section.

- **Secondary:** Background `Green-Pact`, text `White`, pill-shaped. Used for supporting actions.

- **Outline:** Transparent background, 1px `Green-Lemonade` border, text `Green-Lemonade`.



### Cards

- **Dark Variant:** `Darker-Shot` background with a subtle border. Used for premium insights.

- **Light Variant:** `White` background with `border-muted`. Used for dense data or secondary content.

- Cards should have generous internal padding (24px - 32px) to prevent density fatigue.



### Inputs & Forms

- Backgrounds should be clean `White` or high-contrast dark.

- Labels are always visible using `label-sm` Montserrat.

- **Focus State:** Use a 2px `Yellow-Musk` border to indicate active engagement.



### Navigation

- Top navigation should be fixed. Use the logo variant appropriate for the background (e.g., `Logo-TL-fundo-escuro-sem-slogan.png` on dark headers).

- Keep the most important conversion action in the top right as a Primary Button.



### Data Visualizations

- Use `Green-Lemonade` for positive trends/growth.

- Use `Yellow-Musk` for highlights or points of interest.

- Maintain a minimalist aesthetic—no unnecessary grid lines or decorations.

