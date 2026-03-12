import { NavLink } from 'react-router-dom';
import { MessageSquare, Database, FileText, History } from 'lucide-react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

interface SidebarProps {
  className?: string;
}

const navItems = [
  { label: 'Chat Agent', path: '/chat', icon: MessageSquare },
  { label: 'Semantic Layer', path: '/semantic', icon: Database },
  // { label: 'Reports', path: '/reports', icon: FileText },
  // { label: 'History', path: '/history', icon: History },
];

export default function Sidebar({ className }: SidebarProps) {
  return (
    <aside className={twMerge('flex flex-col bg-white py-6', className)}>
      <nav className="flex-1 space-y-1 px-3">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              clsx(
                'group flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-primary/10 text-primary'
                  : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              )
            }
          >
            <item.icon
              size={18}
              className="mr-1 shrink-0 group-[.active]:text-primary"
            />
            {item.label}
          </NavLink>
        ))}
      </nav>
      
      <div className="px-6 py-4 mt-auto">
        <div className="rounded-xl border border-blue-100 bg-blue-50 p-4 shadow-sm">
          <h4 className="text-sm font-semibold text-blue-900">Governance Active</h4>
          <p className="mt-1 text-xs text-blue-700 leading-relaxed">
            All SQL generated is validated against the semantic policy before execution.
          </p>
        </div>
      </div>
    </aside>
  );
}
