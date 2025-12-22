// CarbonMobileBottomBar.tsx
import { Button, OverflowMenu, OverflowMenuItem } from "@carbon/react";
import { Link, useLocation } from "@tanstack/react-router";
import {
  Home,
  Calendar,
  Analytics,
  OverflowMenuHorizontal,
  ChatBot,
} from "@carbon/icons-react";

import "@/styles/bottombar.scss";

export function MobileBottomBar() {
  const { pathname } = useLocation();

  const items = [
    { title: "Home", path: "/", icon: Home },
    { title: "Calendar", path: "/rallyCalendar", icon: Calendar },
    { title: "Rally Analysis", path: "/rallyAnalysis", icon: Analytics },
    { title: "Rally Coach", path: "/rallyCoach", icon: ChatBot },
    {
      title: "More",
      icon: OverflowMenuHorizontal,
      children: [
        { title: "Settings", path: "/settings" },
        { title: "Admin", path: "/admin" },
      ],
    },
  ];

  return (
    <nav className="cmbb" aria-label="Mobile navigation">
      {items.map((item) => {
        const Icon = item.icon ?? OverflowMenuHorizontal;

        // Normal tab (no children)
        if (!item.children || item.children.length === 0) {
          const active = item.path && pathname === item.path;
          return (
            <Button
              key={item.title}
              as={item.path ? Link : "button"}
              to={item.path as string | undefined}
              kind="ghost"
              size="lg"
              className={`cmbb__btn ${active ? "is-active" : ""}`}
              renderIcon={Icon}
              aria-current={active ? "page" : undefined}
            >
              {item.title}
            </Button>
          );
        }

        /*return (
          <div key={item.title} className="cmbb__btn cmbb__btn--more">
            <OverflowMenu
              aria-label={item.title}
              renderIcon={Icon}
              size="lg"
              direction="top"
              flipped
              menuOptionsClass="cmbb__menu"
            >
              {item.children.map((child) => (
                <Link
                  to={child.path}
                  role="menuitem"
                  className="cds--overflow-menu-options__option"
                >
                  <span className="cds--overflow-menu-options__btn">
                    {child.title}
                  </span>
                </Link>
              ))}
            </OverflowMenu>

            <span className="app-bottombar__label">{item.title}</span>
          </div>
        );*/
      })}
    </nav>
  );
}
