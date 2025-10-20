# EVIA Frontend

<div align="center">
  <img src="https://img.shields.io/badge/React-18-blue?style=for-the-badge&logo=react" />
  <img src="https://img.shields.io/badge/TypeScript-5.0-blue?style=for-the-badge&logo=typescript" />
  <img src="https://img.shields.io/badge/Vite-5.0-purple?style=for-the-badge&logo=vite" />
  <img src="https://img.shields.io/badge/Tailwind-3.0-cyan?style=for-the-badge&logo=tailwindcss" />
  <img src="https://img.shields.io/badge/Shadcn/ui-0.0.1-black?style=for-the-badge" />
</div>

## 🎯 Overview

The EVIA Frontend is a modern, responsive React application that provides an intuitive interface for the AI voice assistant. Built with TypeScript, Vite, and Tailwind CSS, it offers real-time voice transcription, AI conversations, and comprehensive user management.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    React Application                        │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   Pages     │  │ Components  │  │   Hooks     │        │
│  │             │  │             │  │             │        │
│  │ • Index     │  │ • AppLayout │  │ • useAuth   │        │
│  │ • Login     │  │ • Transcript│  │ • useRecording│      │
│  │ • Register  │  │ • ChatList  │  │ • useWebSocket│      │
│  │ • Admin     │  │ • UserMgmt  │  │ • useToast  │        │
│  │ • Prompts   │  │ • PromptMgmt│  │             │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │  Services   │  │  Contexts   │  │   Utils     │        │
│  │             │  │             │  │             │        │
│  │ • authService│  │ • AuthContext│  │ • config   │        │
│  │ • chatService│  │ • ToastContext│  │ • utils   │        │
│  │ • promptService│  │             │  │ • types   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Node.js 18+
- npm or yarn

### Local Development

```bash
# 1. Navigate to frontend directory
cd EVIA-frontend

# 2. Install dependencies
npm install

# 3. Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# 4. Start development server
npm run dev

# 5. Open browser
# http://localhost:8080
```

### Docker

```bash
# Build and run with Docker
docker build -t evia-frontend .
docker run -p 8080:8080 evia-frontend
```

## 📁 Project Structure

```
EVIA-frontend/
├── public/                 # Static assets
├── src/
│   ├── components/         # Reusable UI components
│   │   ├── ui/            # Shadcn/ui components
│   │   ├── AppLayout.tsx  # Main layout wrapper
│   │   ├── EviaLogo.tsx   # Logo component
│   │   └── TranscriptPanel.tsx
│   ├── pages/             # Page components
│   │   ├── Index.tsx      # Main chat interface
│   │   ├── Login.tsx      # Authentication
│   │   ├── Register.tsx   # User registration
│   │   ├── AdminDashboard.tsx
│   │   ├── UserManagement.tsx
│   │   └── PromptsManagement.tsx
│   ├── services/          # API services
│   │   ├── authService.ts
│   │   ├── chatService.ts
│   │   └── promptService.ts
│   ├── hooks/             # Custom React hooks
│   │   ├── useAuth.tsx
│   │   ├── useRecording.tsx
│   │   └── useWebSocketMessages.tsx
│   ├── contexts/          # React contexts
│   │   ├── AuthContext.tsx
│   │   └── ToastContext.tsx
│   ├── config/            # Configuration
│   │   └── config.ts
│   ├── types/             # TypeScript types
│   ├── utils/             # Utility functions
│   ├── App.tsx            # Main app component
│   ├── main.tsx           # Application entry point
│   └── index.css          # Global styles
├── package.json
├── vite.config.ts
├── tailwind.config.js
├── tsconfig.json
├── Dockerfile
└── README.md
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the frontend directory:

```env
# Backend Configuration
VITE_BACKEND_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000

# Optional: Override default values
VITE_APP_NAME=EVIA Voice Assistant
VITE_APP_VERSION=1.0.0
```

### Vite Configuration

```typescript
// vite.config.ts
export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 8080,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  }
})
```

## 🎨 UI Components

### Core Components

#### AppLayout
Main layout wrapper with navigation and authentication state.

```typescript
<AppLayout>
  <YourPageContent />
</AppLayout>
```

#### TranscriptPanel
Displays real-time transcription with speaker labels and interim results.

```typescript
<TranscriptPanel 
  segments={transcriptSegments}
  isRecording={isRecording}
/>
```

#### EviaLogo
Branded logo component with customizable styling.

```typescript
<EviaLogo className="text-white" />
```

### Shadcn/ui Components

The project uses Shadcn/ui for consistent, accessible components:

- **Button** - Various button styles and states
- **Input** - Form input fields
- **Card** - Content containers
- **Dialog** - Modal dialogs
- **Toast** - Notification system
- **Table** - Data tables
- **Badge** - Status indicators

## 🔌 API Integration

### Authentication Service

```typescript
// Login user
const { data, error } = await authService.login(username, password);

// Get current user
const user = await authService.getCurrentUser();

// Logout
await authService.logout();
```

### Chat Service

```typescript
// Get user chats
const chats = await chatService.getChats();

// Create new chat
const newChat = await chatService.createChat();

// Get chat transcripts
const transcripts = await chatService.getChatTranscripts(chatId);
```

### WebSocket Integration

```typescript
// Real-time transcription
const { transcriptSegments, isConnected } = useWebSocketMessages(chatId);

// Audio recording
const { isRecording, startRecording, stopRecording } = useRecording();
```

## 🎤 Voice Features

### Real-time Transcription
- Live speech-to-text conversion
- Speaker identification
- Interim and final results
- Visual feedback for recording state

### Audio Recording
- WebRTC-based audio capture
- High-quality audio processing
- Automatic noise reduction
- Browser compatibility

### WebSocket Communication
- Real-time bidirectional communication
- Automatic reconnection
- Connection status monitoring
- Error handling

## 📱 Responsive Design

### Breakpoints
- **Mobile**: < 768px
- **Tablet**: 768px - 1024px
- **Desktop**: > 1024px

### Mobile Features
- Touch-friendly interface
- Swipe gestures
- Optimized audio controls
- Responsive navigation

## 🎯 Key Features

### Authentication
- Secure login/register
- JWT token management
- Automatic token refresh
- Protected routes

### Chat Interface
- Real-time conversations
- Message history
- Chat management
- Export functionality

### Admin Dashboard
- User management
- System monitoring
- Configuration settings
- Analytics overview

### Prompt Management
- System prompt configuration
- Multi-language support
- Version control
- A/B testing

## 🧪 Testing

```bash
# Run unit tests
npm test

# Run tests with coverage
npm run test:coverage

# Run E2E tests
npm run test:e2e

# Run all tests
npm run test:all
```

### Test Structure
```
src/
├── __tests__/
│   ├── components/
│   ├── pages/
│   ├── hooks/
│   └── services/
├── __mocks__/
└── test-utils/
```

## 🚀 Build & Deployment

### Development Build

```bash
npm run dev
```

### Production Build

```bash
npm run build
npm run preview
```

### Docker Build

```bash
docker build -t evia-frontend .
docker run -p 8080:8080 evia-frontend
```

## 📊 Performance Optimization

### Code Splitting
- Route-based code splitting
- Lazy loading of components
- Dynamic imports

### Bundle Optimization
- Tree shaking
- Dead code elimination
- Asset optimization

### Runtime Performance
- React.memo for component memoization
- useMemo and useCallback for expensive operations
- Virtual scrolling for large lists

## 🔒 Security

### Authentication
- JWT token storage
- Automatic token refresh
- Secure logout
- Route protection

### Data Protection
- Input sanitization
- XSS prevention
- CSRF protection
- Secure API communication

## 🎨 Styling

### Tailwind CSS
- Utility-first CSS framework
- Responsive design
- Dark mode support
- Custom color palette

### Design System
- Consistent spacing
- Typography scale
- Color scheme
- Component variants

## 🔧 Development Tools

### Code Quality
- ESLint for linting
- Prettier for formatting
- TypeScript for type safety
- Husky for git hooks

### Development Experience
- Hot module replacement
- Fast refresh
- Source maps
- Error overlay

## 📱 Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run linting and tests
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](../LICENSE) file for details.

---

<div align="center">
  <p>Built with ❤️ using React and modern web technologies</p>
</div>