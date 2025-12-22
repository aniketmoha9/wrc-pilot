import { Outlet, createRootRoute } from "@tanstack/react-router";

import NotFound from "../components/common/NotFound";


export const Route = createRootRoute({
  component: () => (
    <div className="bg-cds-background min-h-[calc(100dvh-47px)]">
      <Outlet />

    </div>
  ),
  notFoundComponent: () => <NotFound />,
});
