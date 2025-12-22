import React from "react";

interface HeroSectionProps {
  imageSrc?: string;
  title?: string;
}

export const HeroSection: React.FC<HeroSectionProps> = ({
  imageSrc = "/assets/images/wrc-cars.png",
  title = "2026 FIA World Rally Championship calendar revealed",
}) => {
  return (
    <div className="relative w-full">
      <div className="relative w-full overflow-hidden">
        <img
          src={imageSrc}
          alt="WRC Rally Cars"
          className="mb-0.5 max-h-[500px] w-full object-cover object-top"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-[#161616] to-transparent opacity-100"></div>
        <h2 className="absolute bottom-0 left-0 pl-4 pr-4 font-light text-white">
          {title}
        </h2>
      </div>
    </div>
  );
};
