# SmartAMR Frontend - Testing & QA Guide

## Testing Strategy

The SmartAMR frontend is built with testing in mind. This guide covers manual QA, automated testing setup, and deployment verification.

## 📋 Manual QA Checklist

### Authentication (Login/Signup)
- [ ] Sign up with valid email and password
- [ ] Verify JWT token is stored in localStorage
- [ ] Sign up with invalid email format (error displayed)
- [ ] Sign up with weak password (error displayed)
- [ ] Login with valid credentials
- [ ] Login with invalid credentials (error displayed)
- [ ] Logout clears localStorage and redirects
- [ ] Protected routes redirect to login when unauthenticated
- [ ] Token persists across page refresh

### Prediction Form
- [ ] All form fields render correctly
- [ ] Form validation works (empty field error)
- [ ] Age validation (0, negative numbers rejected)
- [ ] Organism field accepts text input
- [ ] Specimen type dropdown works
- [ ] Infection site dropdown works
- [ ] Comma-separated values for comorbidities work
- [ ] Form submission shows loading state
- [ ] Form submission calls API endpoint
- [ ] Error handling for failed submission

### Results Display
- [ ] Prediction results display all sections
- [ ] Confidence score bar displays correctly
- [ ] Antibiotic list shows all items
- [ ] Resistance levels color-coded correctly
  - [ ] Green for Susceptible
  - [ ] Yellow for Intermediate
  - [ ] Red for Resistant
- [ ] SHAP features display (if available)
- [ ] LLM explanation displays (if available)
- [ ] Recommended antibiotics highlighted
- [ ] "Ask Co-Pilot" button navigates to chat
- [ ] "New Prediction" button resets form

### Chat Interface
- [ ] Chat session starts with current prediction
- [ ] Messages display correctly (user/assistant)
- [ ] Message input focuses after sending
- [ ] Loading indicator shows while waiting
- [ ] Timestamps display correctly
- [ ] Sources display (if available)
- [ ] Auto-scroll to latest message works
- [ ] Empty state displays before first message
- [ ] Error handling for failed messages

### Navigation
- [ ] Navbar displays correctly
- [ ] Navigation links work
- [ ] Mobile menu opens/closes
- [ ] Authentication state affects nav items
- [ ] User can logout from navbar
- [ ] Search functionality (if available)

### Responsive Design
- [ ] Layout works on mobile (375px)
- [ ] Layout works on tablet (768px)
- [ ] Layout works on desktop (1024px+)
- [ ] Touch targets are adequate (48px+)
- [ ] Text is readable without zooming
- [ ] Images are responsive
- [ ] Forms stack properly on mobile

### Performance
- [ ] Page loads in < 3 seconds
- [ ] API requests complete reasonable time
- [ ] No console errors or warnings
- [ ] Images are optimized
- [ ] Bundle size is acceptable

### Accessibility
- [ ] Form labels present and associated
- [ ] Keyboard navigation works (Tab, Enter)
- [ ] Focus states visible
- [ ] Color contrast meets WCAG AA
- [ ] Error messages are descriptive
- [ ] Alt text on images (if any)

### Error Handling
- [ ] API errors display user-friendly message
- [ ] Network timeout handled
- [ ] 401 redirects to login
- [ ] 404 shows error page
- [ ] Form validation prevents invalid submission
- [ ] Loading error shows retry button

### Browser Compatibility
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)
- [ ] Mobile Safari
- [ ] Chrome Mobile

## 🧪 Automated Testing Setup

### Unit Tests (with Jest)

```bash
npm install --save-dev jest @testing-library/react @testing-library/jest-dom ts-jest @types/jest
```

**jest.config.cjs**:
```javascript
module.exports = {
  preset: 'ts-jest',
  testEnvironment: 'jsdom',
  roots: ['<rootDir>/src'],
  testMatch: ['**/__tests__/**/*.ts?(x)', '**/?(*.)+(spec|test).ts?(x)'],
  moduleNameMapper: {
    '^@/(.*)$': '<rootDir>/src/$1',
  },
  setupFilesAfterEnv: ['<rootDir>/src/setupTests.ts'],
};
```

**Example Test**:
```typescript
// src/components/common/__tests__/Button.test.tsx
import { render, screen } from '@testing-library/react';
import { Button } from '../Button';

describe('Button Component', () => {
  it('renders button with children', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });

  it('applies primary variant by default', () => {
    render(<Button>Submit</Button>);
    const button = screen.getByRole('button');
    expect(button).toHaveClass('bg-primary-600');
  });

  it('shows loading state', () => {
    render(<Button loading>Loading</Button>);
    expect(screen.getByRole('button')).toBeDisabled();
  });
});
```

### E2E Tests (with Playwright)

```bash
npm install --save-dev @playwright/test
npx playwright install
```

**playwright.config.ts**:
```typescript
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',
  use: {
    baseURL: 'http://localhost:5173',
    trace: 'on-first-retry',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
  ],
  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:5173',
    reuseExistingServer: !process.env.CI,
  },
});
```

**Example E2E Test**:
```typescript
// e2e/auth.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Authentication', () => {
  test('signup flow', async ({ page }) => {
    await page.goto('/signup');
    await page.fill('input[type="text"]', 'John Doe');
    await page.fill('input[type="email"]', 'john@example.com');
    await page.fill('input[type="password"]:first-of-type', 'SecurePass123');
    await page.fill('input[type="password"]:last-of-type', 'SecurePass123');
    await page.click('button:has-text("Create Account")');
    
    await expect(page).toHaveURL('/predict');
  });

  test('login flow', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[type="email"]', 'john@example.com');
    await page.fill('input[type="password"]', 'SecurePass123');
    await page.click('button:has-text("Sign In")');
    
    await expect(page).toHaveURL('/predict');
  });
});
```

```bash
npm test  # Run all tests
npm test -- --ui  # UI mode
npx playwright test  # Run E2E
```

## 🔍 Code Quality

### ESLint
```bash
npm run lint
npm run lint:fix
```

### TypeScript Check
```bash
npm run type-check
```

### Prettier Formatting
```bash
npm run format
```

### Bundle Analysis
```bash
npm install -g vite-plugin-visualizer
npm run build:prod -- --analyze
```

## 🚀 Pre-Deployment Checks

### Staging Environment
1. Deploy to staging environment
2. Run full manual QA suite
3. Load testing with 100+ concurrent users
4. API integration testing
5. Database backup and restore test

### Security Checklist
- [ ] No hardcoded secrets in code
- [ ] HTTPS enforced
- [ ] CORS properly configured
- [ ] Input validation in place
- [ ] XSS prevention implemented
- [ ] CSRF token handling (if needed)
- [ ] Sensitive data not logged
- [ ] Dependencies up to date

### Performance Checklist
- [ ] Lighthouse score > 90
- [ ] Core Web Vitals pass
- [ ] Bundle size acceptable
- [ ] No memory leaks
- [ ] API response times < 500ms
- [ ] Database queries optimized

### Functionality Checklist
- [ ] All features work as designed
- [ ] Error messages are helpful
- [ ] Loading states present
- [ ] Responsive on all devices
- [ ] Keyboard navigation works
- [ ] Screen reader compatible

## 📊 Production Monitoring

### Metrics to Track
1. **Error Rate**: Should be < 0.1%
2. **API Latency**: Should be < 500ms p95
3. **Page Load Time**: Should be < 3s
4. **Uptime**: Should be > 99.9%
5. **User Session Duration**: Track engagement
6. **Conversion Rate**: For business goals

### Tools
- **Error Tracking**: Sentry
- **Analytics**: Segment, Google Analytics
- **Performance**: New Relic, Datadog
- **Uptime**: Pingdom, StatusPage.io
- **Logs**: ELK Stack, Splunk

## 📝 Regression Testing

After each deployment:
1. Test all critical user journeys
2. Verify data integrity
3. Check third-party integrations
4. Validate API contracts
5. Smoke test common workflows

## 🐛 Bug Report Template

When reporting bugs:
```
**Title**: Brief description

**Environment**: 
- Browser: Chrome 120
- OS: Windows 11
- Device: Desktop

**Steps to Reproduce**:
1. Navigate to...
2. Click on...
3. Observe...

**Expected**: 
What should happen

**Actual**: 
What actually happens

**Screenshots**: 
Attach if applicable

**Console Errors**: 
Any JS errors?
```

## 📚 Reference

- [Testing Library Docs](https://testing-library.com/docs/react-testing-library/intro/)
- [Playwright Docs](https://playwright.dev/)
- [Jest Docs](https://jestjs.io/docs/getting-started)
- [Web Vitals](https://web.dev/vitals/)
- [WCAG Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)

---

**Last Updated**: 2024
**Version**: 1.0
