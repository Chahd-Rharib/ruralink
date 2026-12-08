# Module React — Assistant IA RURALINK

Composants TypeScript + Tailwind pour intégrer le chatbot Gemini en dual-mode
(widget flottant + plein écran) dans une app React / Next.js.

## Fichiers

| Fichier | Rôle |
|---------|------|
| `src/context/ChatbotContext.tsx` | État partagé (messages, mode, loading) |
| `src/components/FloatingChatbotWidget.tsx` | FAB + fenêtre flottante |
| `src/components/FullPageChatbot.tsx` | Vue plein écran immersive |
| `src/components/ChatbotHeaderButton.tsx` | Bouton navbar → plein écran |
| `src/components/MessageList.tsx` | Rendu Markdown + indicateur de frappe |
| `api/chat/route.ts` | Route API Next.js (App Router) |

## Installation

```bash
npm install @google/genai lucide-react
# Tailwind déjà présent dans le projet
```

## Intégration

```tsx
// app/layout.tsx (ou _app.tsx)
import { ChatbotProvider } from "@/chatbot-react/src/context/ChatbotContext";
import { FloatingChatbotWidget } from "@/chatbot-react/src/components/FloatingChatbotWidget";
import { FullPageChatbot } from "@/chatbot-react/src/components/FullPageChatbot";

export default function RootLayout({ children }) {
  return (
    <html>
      <body>
        <ChatbotProvider apiBase={process.env.NEXT_PUBLIC_CHAT_URL || "http://localhost:3000"}>
          {/* Navbar */}
          <header>
            … 
            <ChatbotHeaderButton />
          </header>

          {children}

          <FloatingChatbotWidget />
          <FullPageChatbot />
        </ChatbotProvider>
      </body>
    </html>
  );
}
```

### Contexte de page

```tsx
const { setPageContext } = useChatbot();
useEffect(() => {
  setPageContext(`Page actuelle : section « Carte »`);
}, [activeTab]);
```

## Backend

Deux options :

1. **Serveur Express existant** (`../../server/server.js`) — déjà branché sur les données RURALINK (RAG douars/communes).  
   `npm start` à la racine du projet.

2. **Route Next.js** — copier `api/chat/route.ts` vers `app/api/chat/route.ts`  
   et définir `GEMINI_API_KEY` dans `.env.local`.

## Variables d'environnement

```
GEMINI_API_KEY=votre_clé
GEMINI_MODEL=gemini-2.5-flash
NEXT_PUBLIC_CHAT_URL=http://localhost:3000   # si backend Express séparé
```
