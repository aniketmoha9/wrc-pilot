import { createFileRoute } from "@tanstack/react-router";
import { useEffect } from "react";
import { useAtom } from "jotai";
import { hideWxoAtom } from "@/atoms/wxoStore.ts";

import "./../../styles/rallyCoach.css";

export const Route = createFileRoute("/_layout/rallyCoach")({
  component: rallyCoach,
});

function rallyCoach() {
  const [hideWxo, setHideWxo] = useAtom(hideWxoAtom);
  useEffect(() => {
    // Show the widget when this route is active
    setHideWxo(false);

    // Hide when leaving the route and cleanup
    return () => {
      setHideWxo(true);
    };
  }, []);

  return <div></div>;
}
