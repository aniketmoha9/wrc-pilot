import {
  Button,
  Header as CarbonHeader,
  HeaderContainer,
  HeaderGlobalBar,
  HeaderMenuButton,
  HeaderMenuItem,
  HeaderName,
  HeaderNavigation,
  HeaderSideNavItems,
  SideNav,
  SideNavItems,
  SkipToContent,
} from "@carbon/react";
import { useQueryClient } from "@tanstack/react-query";
import { Link } from "@tanstack/react-router";
import type { UserPublic } from "../../client";
import useAuth from "../../hooks/useAuth";
import { Login } from "@carbon/icons-react";

export function Header() {
  const { logout } = useAuth();
  const queryClient = useQueryClient();
  const currentUser = queryClient.getQueryData<UserPublic>(["currentUser"]);
  const handleLogout = () => {
    logout();
  };

  const navItems: {
    title: string;
    path: string;
  }[] = [
    { title: "Home", path: "/" },
    { title: "Calendar", path: "/rallyCalendar" },
    { title: "Rally Analysis", path: "/rallyAnalysis" },
    { title: "Rally Coach", path: "/rallyCoach" },
  ];

  return (
    <HeaderContainer
      render={({ isSideNavExpanded, onClickSideNavExpand }: any) => (
        <>
          <CarbonHeader aria-label=" - WRC Fan Area">
            <SkipToContent />
            <HeaderMenuButton
              aria-label={isSideNavExpanded ? "Close menu" : "Open menu"}
              onClick={onClickSideNavExpand}
              isActive={isSideNavExpanded}
              aria-expanded={isSideNavExpanded}
            />

            <HeaderName href="/">- WRC Fan Engagement App</HeaderName>
            <HeaderNavigation aria-label="WRC Fan Engagement App">
              {navItems.map((item) => (
                <HeaderMenuItem as={Link} key={item.title} to={item.path}>
                  {item.title}
                </HeaderMenuItem>
              ))}
            </HeaderNavigation>

            <HeaderGlobalBar>
              <div className="h-full">
                <Button
                  kind="ghost"
                  onClick={handleLogout}
                  className="flex h-12 items-center"
                >
                  <Login className="h-5 w-5" />
                </Button>
              </div>
            </HeaderGlobalBar>

            <SideNav
              aria-label="Side navigation"
              expanded={isSideNavExpanded}
              isPersistent={false}
              onSideNavBlur={onClickSideNavExpand}
            >
              <SideNavItems>
                <HeaderSideNavItems>
                  {navItems.map((item) => (
                    <HeaderMenuItem key={item.title} href={item.path}>
                      {item.title}
                    </HeaderMenuItem>
                  ))}
                  <HeaderMenuItem>
                    <button onClick={handleLogout} className="text-red-500">
                      Logout
                    </button>
                  </HeaderMenuItem>
                </HeaderSideNavItems>
              </SideNavItems>
            </SideNav>
          </CarbonHeader>
        </>
      )}
    />
  );
}
