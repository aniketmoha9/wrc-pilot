import { Outlet, createFileRoute, redirect } from "@tanstack/react-router";
import { Loading, HeaderContainer } from "@carbon/react";

import { Header } from "../components/common/Header";
import { MobileHeader } from "../components/common/MobileHeader";
import { MobileBottomBar } from "../components/common/MobileBottomBar";
import useAuth, { isLoggedIn } from "../hooks/useAuth";
import { useEffect } from "react";
import { useWXOAgent } from "@/hooks/useWXOAgent.ts";
import { useAtom } from "jotai";
import { hideWxoAtom } from "@/atoms/wxoStore.ts";

export const Route = createFileRoute("/_layout")({
  component: Layout,
  beforeLoad: async () => {
    if (!isLoggedIn()) {
      throw redirect({
        to: "/login",
      });
    }
  },
});

function Layout() {
  const { isLoading } = useAuth();
  const { isChatOpen, setIsChatOpen, isChatInitialized } = useWXOAgent();
  const [hideWxo, setHideWxo] = useAtom(hideWxoAtom);

  useEffect(() => {
    setIsChatOpen(true);
  }, []);

  useEffect(() => {
    if (hideWxo && isChatInitialized) {
      setIsChatOpen(false);
    } else if (!hideWxo) {
      setIsChatOpen(true);
    }
  }, [hideWxo, isChatInitialized]);

  return (
    <div className="relative">
      <div className="hidden md:block">
        <div className="h-[47px]">
          <Header />
        </div>
      </div>
      <div className="block md:hidden">
        <div className="fixed top-0 z-20 h-[60px] w-full bg-[#161616]">
          <MobileHeader />
        </div>
        <div className="pb-[60px]"></div>
      </div>
      <div
        id="rally-coach-wxo-container"
        className={`h-[calc(100dvh-135px)] md:h-[calc(100dvh-48px)] ${hideWxo ? "hidden" : ""}`}
      ></div>

      <MobileBottomBar />
      {isLoading ? (
        <Loading />
      ) : (
        <div className="pb-24">
          <Outlet />
        </div>
      )}
    </div>
  );
}
