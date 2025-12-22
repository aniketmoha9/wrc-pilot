import React from 'react';
import { Button } from '@carbon/react';
import { Link } from '@tanstack/react-router';

interface DesktopNavigationProps {
  activePath?: string;
}

export const DesktopNavigation: React.FC<DesktopNavigationProps> = ({
  activePath = "/"
}) => {
  const navItems = [
    { path: "/", label: "Home" },
    { path: "/rallyCalendar", label: "Calendar" },
    { path: "/raceAnalysis", label: "Race Analysis" },
    { path: "/rallyCoach", label: "Rally Coach" },
    { path: "/settings", label: "Settings" }
  ];

  return (
    <div className="hidden sm:block py-6 px-4">
      <div className="flex justify-center gap-6">
        {navItems.map((item) => (
          <Link
            key={item.path}
            to={item.path}
            className="no-underline"
          >
            <Button
              kind={activePath === item.path ? "primary" : "ghost"}
              size="lg"
              className="min-w-[120px]"
            >
              {item.label}
            </Button>
          </Link>
        ))}
      </div>
    </div>
  );
};
