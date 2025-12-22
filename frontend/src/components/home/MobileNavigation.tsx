import React from 'react';
import { Link } from '@tanstack/react-router';

interface MobileNavigationProps {
  activePath?: string;
}

export const MobileNavigation: React.FC<MobileNavigationProps> = ({
  activePath = "/"
}) => {
  const navItems = [
    { path: "/", label: "Home", icon: "🏠" },
    { path: "/rallyCalendar", label: "Calendar", icon: "📅" },
    { path: "/raceAnalysis", label: "Analysis", icon: "📊" },
    { path: "/rallyCoach", label: "Coach", icon: "👨‍🏫" },
    { path: "/settings", label: "More", icon: "⋯" }
  ];

  return (
    <div className="fixed bottom-0 left-0 right-0 bg-ui-background border-t border-ui-background-hover sm:hidden">
      <div className="flex justify-around py-2">
        {navItems.map((item) => (
          <Link
            key={item.path}
            to={item.path}
            className={`flex flex-col items-center ${
              activePath === item.path ? 'text-ui-text-primary' : 'text-ui-text-secondary'
            } hover:text-ui-text-primary transition-colors`}
          >
            <span className="text-xl">{item.icon}</span>
            <span className="text-xs">{item.label}</span>
          </Link>
        ))}
      </div>
    </div>
  );
};
