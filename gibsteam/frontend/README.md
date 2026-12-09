# SPMI Informatics (OBELIKS)

A comprehensive frontend web application designed for academic curriculum management, student grading, and outcome-based education tracking. The application supports various stakeholders, including administrators, lecturers (dosen), and students (mahasiswa).

## Overview

This project serves as the frontend for the Internal Quality Assurance System (SPMI - Sistem Penjaminan Mutu Internal) for an Informatics department. It solves the complex problem of mapping academic curricula, tracking the relationships between Learning Outcomes (CPL/CPMK) and Subjects (Mata Kuliah), managing student grades, and providing analytical insights into student performance based on curriculum standards.

## Features

- **Role-Based Authentication**: Secure login and session management tailored for Admins, Lecturers, and Students, complete with JWT refresh token handling.
- **Curriculum Management**: CRUD operations for Curricula, Graduate Profiles (Profil Lulusan), Course Learning Outcomes (CPMK), and Subjects (Mata Kuliah).
- **Matrix Mapping**: Interactive matrices mapping relationships (e.g., CPL vs. PL, CPMK vs. MK).
- **Grades Management**: Input, edit, and view grades for students per academic period.
- **Student Dashboard**: Performance tracking, grade maps (Peta Nilai), and metrics for individual students.
- **Academic Advisory (Dosen Wali)**: Assignment and monitoring of students under academic advisors.
- **Excel Export/Import Ready**: Integrated with `exceljs` for complex spreadsheet operations.
- **Data Visualization**: Charts and graphs using Chart.js to visualize academic metrics.

## Tech Stack

- **Framework**: Vue 3 (Composition API)
- **Build Tool**: Vite
- **State Management**: Pinia
- **Routing**: Vue Router
- **HTTP Client**: Axios
- **Styling**: Bootstrap 5, SCSS/SASS, Vanilla CSS
- **Charts**: Chart.js with vue-chartjs
- **Icons**: Remix Icon
- **Typography**: Inter and Montserrat (via @fontsource)
- **Excel Parsing**: exceljs
- **Tooling**: ESLint, Prettier
- **Package Manager**: npm

## Project Structure

```text
src/
├── api/          # Axios instance configuration, interceptors, and all API endpoint declarations.
├── assets/       # Global CSS, fonts, and static assets.
├── components/   # Reusable UI components (Header, Sidebar, Modals, Pagination, etc.).
├── composables/  # Vue Composition API functions for shared logic (e.g., usePermissions).
├── router/       # Vue Router configuration, route definitions, and navigation guards.
├── stores/       # Pinia state management stores modularized by domain (auth, nilaiMk, mataKuliah, etc.).
├── views/        # Page-level Vue components mapped directly to routes.
```

## Installation

Clone the repository and install the dependencies:

```bash
# Clone the repository
git clone <TODO: repository-url>
cd <TODO: repository-directory>

# Install dependencies
npm install
```

## Running the Project

The project uses Vite for lightning-fast development and optimized builds. Use the following scripts defined in `package.json`:

- **Development Server**: Starts a local dev server with hot module replacement (HMR).
  ```bash
  npm run dev
  ```
- **Production Build**: Compiles and minifies the application for production.
  ```bash
  npm run build
  ```
- **Preview Build**: Boots up a local static web server that serves the files from the `dist` folder to preview the production build locally.
  ```bash
  npm run preview
  ```

## Environment Variables

The project requires environment variables to function correctly. Create a `.env` file in the root directory.

- `VITE_API_BASE_URL` (Required): The base URL for backend API requests (e.g., `https://api.example.com/api`).
- `VITE_DEFAULT_KURIKULUM_ID` (Optional): Default curriculum ID used for routing fallbacks.
- `VITE_KURIKULUM_TITLE` (Optional): Title display for the current curriculum.
- `VITE_KURIKULUM_MIN_SKS` (Optional): Minimum SKS required.

## Authentication

Authentication is handled via JSON Web Tokens (JWT).

1. The user logs in via endpoints targeting their specific role (Admin, Dosen, Mahasiswa).
2. The `auth` Pinia store saves the received token to `localStorage` and maintains the reactive session state.
3. Axios interceptors (configured in `src/api/index.js`) automatically append the `Bearer` token to the headers of outgoing requests.
4. If a response returns a `401 Unauthorized`, an interceptor automatically attempts to refresh the token, queuing any parallel requests until the handshake is complete.

## API Integration

All frontend-backend communication is centralized in `src/api/index.js`. It exports an Axios instance (`axiosInstance`) configured with base URLs and interceptors, alongside named exported functions (e.g., `getMKList`, `updateNilaiMk`) that wrap individual endpoint calls. This allows components and stores to import API calls declaratively without handling HTTP protocol details.

## State Management

Pinia is used for global state management. The `src/stores` directory is highly modularized, with individual files for specific domains (e.g., `auth.js`, `kurikulum.js`, `nilaiMk.js`). Stores utilize the Vue Composition API setup syntax to expose reactive state (`ref`, `computed`) and business logic functions (actions) that interface with the API layer.

## Routing

Vue Router manages client-side navigation. The configuration in `src/router/index.js` defines all paths, nested routes (children), and metadata (`meta.title`, `meta.roles`). A global navigation guard (`router.beforeEach`) enforces security by validating active sessions and role-based access before permitting route transitions.

## Code Style

- **Composition API**: Uses Vue 3 `<script setup>` syntax for concise, reactive component logic.
- **Formatting & Linting**: Maintained strictly via ESLint and Prettier.
- **Documentation**: Professional JSDoc formatting is used across stores, API handlers, and composables to define parameters and return types clearly.
- **Modularity**: Logic is heavily decoupled (Components handle UI, Stores handle state, API layer handles HTTP).

## Deployment

The application can be deployed to any static hosting provider.

1. Run `npm run build` to generate the production assets in the `dist/` directory.
2. Upload the contents of the `dist/` directory to your hosting service (e.g., Vercel, Netlify, Nginx, or Apache).
3. Ensure the web server is configured to rewrite all routes to `index.html` (SPA routing).

## Future Improvements

- Add a comprehensive automated testing suite (unit tests with Vitest, end-to-end tests with Cypress) to safeguard critical grade-calculation logic.
- Implement robust frontend pagination and infinite scrolling for endpoints returning large academic datasets to improve performance.
- Introduce strict TypeScript definitions to replace the current JavaScript/JSDoc approach for stronger compile-time safety on complex data matrices.

## License

This project is intended for academic purposes. All rights reserved unless otherwise specified.
