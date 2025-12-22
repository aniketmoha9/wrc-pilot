import React from "react";
import { ClickableTile } from "@carbon/react";
import { Chat } from "@carbon/icons-react";

interface RallyCoachSectionProps {
  text?: string;
  href?: string;
}

export const RallyCoachSection: React.FC<RallyCoachSectionProps> = ({
  text = "Ask the Rally coach for a summary!",
  href = "/rallyCoach",
}) => {
  return (
    <div className="sm:py-4 sm:px-4 sm:mb-20 mb-16 px-3 py-3">
      <ClickableTile href={href} className="!p-0" aria-label={text}>
        <div className="sm:px-6 sm:py-4 flex w-full items-center justify-between border border-white/40 bg-transparent px-4 py-3 text-white">
          <span className="sm:text-lg text-base font-semibold">{text}</span>
          <Chat size={20} />
        </div>
      </ClickableTile>
    </div>
  );
};
