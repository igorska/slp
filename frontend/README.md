# NHTSA Chat UI

React + TypeScript frontend for the NHTSA Vehicle Defect Analysis Agent.

## Features

- ChatGPT-like user interface
- Real-time streaming responses
- Conversation history management
- Markdown rendering with syntax highlighting
- Responsive design (mobile-friendly)
- Dark theme

## Development

1. Install dependencies:
```bash
npm install
```

2. Start development server:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

### Environment Variables

Create a `.env` file (optional, defaults to `http://localhost:8000`):
```
VITE_API_BASE_URL=http://localhost:8000
```

## Building for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

## Docker

The frontend can be run in Docker as part of the docker-compose setup:

```bash
docker-compose up frontend
```

Or build the image manually:

```bash
docker build -t nhtsa-frontend .
docker run -p 3000:80 nhtsa-frontend
```

## Project Structure

```
frontend/
├── src/
│   ├── components/     # React components
│   │   ├── Sidebar.tsx
│   │   ├── ChatArea.tsx
│   │   ├── MessageBubble.tsx
│   │   └── ChatInput.tsx
│   ├── hooks/          # Custom React hooks
│   │   ├── useChat.ts
│   │   └── useConversations.ts
│   ├── services/       # API client
│   │   └── api.ts
│   ├── types/          # TypeScript types
│   │   └── index.ts
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── public/
├── package.json
├── vite.config.ts
└── tailwind.config.js
```

## API Integration

The frontend communicates with the FastAPI backend through:

- `POST /api/query/stream` - Stream messages (SSE)
- `GET /api/conversations` - List all conversations
- `GET /api/conversations/{id}` - Get specific conversation
- `DELETE /api/conversations/{id}` - Delete conversation

## Technologies

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **React Markdown** - Markdown rendering
