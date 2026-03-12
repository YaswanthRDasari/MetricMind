import { createBrowserRouter, Navigate } from 'react-router-dom';
import ProtectedRoute from '@/components/shared/ProtectedRoute';

// Lazy loading could be used here, but for simplicity we import directly
// (We will create these components next)
import LoginPage from '@/pages/LoginPage';
import ChatPage from '@/pages/ChatPage';
import SemanticLayerPage from '@/pages/SemanticLayerPage';

export const router = createBrowserRouter([
  {
    path: '/login',
    element: <LoginPage />,
  },
  {
    path: '/',
    element: <ProtectedRoute />, // Wrap all authenticated routes
    children: [
      {
        path: '/',
        element: <Navigate to="/chat" replace />,
      },
      {
        path: '/chat',
        element: <ChatPage />,
      },
      {
        path: '/semantic',
        element: <SemanticLayerPage />,
      },
      // { path: '/reports', element: <ReportsPage /> }, // Future scope
      // { path: '/history', element: <HistoryPage /> }, // Future scope
      {
        path: '*',
        element: <Navigate to="/chat" replace />,
      },
    ],
  },
]);
