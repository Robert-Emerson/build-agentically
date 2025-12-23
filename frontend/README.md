# Research Paper App - Frontend

SvelteKit frontend for the research paper writing application.

## Setup

```bash
npm install
```

## Development

```bash
npm run dev
```

The app runs at http://localhost:5173 and proxies API calls to the backend at http://localhost:8000.

## Build

```bash
npm run build
npm run preview  # Preview production build
```

## Type Checking

```bash
npm run check        # Run once
npm run check:watch  # Watch mode
```

## Testing

### First-time setup

Install Playwright browsers:

```bash
npm run test:install
```

### Running tests

```bash
# Run all tests (headless)
npm run test

# Run tests with interactive UI
npm run test:ui

# Run tests with visible browser
npm run test:headed
```

### Test files

- `tests/projects.spec.ts` - Project creation and management tests
- `tests/documents.spec.ts` - Document creation and editing tests

**Note:** Tests require the backend to be running at http://localhost:8000.
