import { LogOut, Activity } from 'lucide-react';
import { useAuthStore } from '@/store/authStore';

export default function Navbar() {
  const { user, logout } = useAuthStore();

  return (
    <header className="flex h-16 shrink-0 items-center border-b bg-white px-6 shadow-sm">
      <div className="flex items-center gap-2">
        <div className="flex h-8 w-8 items-center justify-center rounded-md bg-primary text-primary-foreground">
          <Activity size={18} strokeWidth={3} />
        </div>
        <span className="text-xl font-bold tracking-tight text-gray-900">
          MetricMind
        </span>
      </div>

      <div className="ml-auto flex items-center gap-4">
        {user && (
          <div className="text-sm font-medium text-gray-600">
            {user.username} <span className="text-xs text-gray-400">({user.role})</span>
          </div>
        )}
        <button
          onClick={logout}
          className="flex items-center gap-2 rounded-md border border-gray-200 bg-white px-3 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-50 hover:text-gray-900 transition-colors"
        >
          <LogOut size={16} />
          Sign Out
        </button>
      </div>
    </header>
  );
}
