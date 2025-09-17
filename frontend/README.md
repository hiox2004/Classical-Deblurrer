# Image Deblurrer Interface

A modern, responsive image deblurring interface built with Next.js, React, and Tailwind CSS. Features the Richardson-Lucy deconvolution algorithm simulation with beautiful UI components and animations.

## ✨ Features

- **Drag & Drop Upload**: Intuitive file upload with visual feedback
- **Parameter Controls**: Adjustable blur type, iterations, and algorithm-specific parameters
- **Interactive Comparison**: Side-by-side and slider-based before/after comparison
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Beautiful UI**: Glass-morphism effects, gradient backgrounds, and smooth animations
- **Error Handling**: Comprehensive error states and user feedback

## 🚀 Installation

All dependencies are already included in the project. Simply run:

\`\`\`bash
# Install dependencies
npm install

# Start development server
npm run dev
\`\`\`

Open [http://localhost:3000](http://localhost:3000) to view the application.

## 📦 Dependencies

### Core Dependencies
- **Next.js 15.5.3** - React framework
- **React 19.1.1** - UI library
- **Tailwind CSS 4.1.13** - Styling framework
- **TypeScript 5.9.2** - Type safety

### UI Components
- **lucide-react** - Beautiful icons
- **react-dropzone** - Drag and drop file upload
- **class-variance-authority** - Component variants
- **tailwind-merge** - Tailwind class merging
- **tailwindcss-animate** - CSS animations

## 🎨 Design System

### Color Palette
- **Primary**: Warm amber/orange (`oklch(0.65 0.15 45)`)
- **Secondary**: Emerald green (`oklch(0.68 0.12 165)`)
- **Background**: Pure white with subtle gradients
- **Cards**: Light beige/cream with glass effects

### Typography
- **Font**: Geist Sans (primary), Geist Mono (code)
- **Hierarchy**: Clear visual hierarchy with proper contrast

## 🔧 Usage

1. **Upload Image**: Drag and drop or click to select an image file
2. **Configure Parameters**: 
   - Choose blur type (Auto, Gaussian, or Motion)
   - Adjust iterations (10-100)
   - Set type-specific parameters
3. **Process**: Click "Process Image" to simulate deblurring
4. **Compare**: View results in side-by-side or interactive slider mode
5. **Download**: Save the enhanced image

## 🏗️ Project Structure

\`\`\`
├── app/
│   ├── page.tsx          # Main application page
│   ├── layout.tsx        # Root layout
│   └── globals.css       # Global styles and theme
├── components/
│   ├── image-upload.tsx      # Drag & drop upload component
│   ├── parameter-controls.tsx # Algorithm parameter controls
│   ├── image-comparison.tsx   # Before/after comparison
│   └── ui/               # Reusable UI components (50+ components)
└── lib/
    └── utils.ts          # Utility functions
\`\`\`

## 🎯 Key Components

### ImageUpload
- Drag and drop functionality
- File type validation
- Visual feedback states
- Error handling

### ParameterControls
- Dynamic parameter visibility
- Smooth animations
- Real-time value updates
- Color-coded sections

### ImageComparison
- Tabbed interface
- Interactive slider comparison
- Download functionality
- Responsive layout

## 🚀 Build & Deploy

\`\`\`bash
# Build for production
npm run build

# Start production server
npm start
\`\`\`

The application is ready for deployment on Vercel, Netlify, or any Node.js hosting platform.
