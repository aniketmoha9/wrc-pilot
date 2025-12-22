import { AiLabel } from "@carbon/icons-react";

type RallyInsightSectionProps = {
  imgUrl: string;
  title: string;
  text: string;
};

export const RallyInsightSection = ({
  imgUrl,
  title,
  text,
}: RallyInsightSectionProps) => {
  return (
    <>
      <div className="relative px-4 py-4">
        <div className="relative z-10 flex flex-col gap-4">
          <div className="flex justify-between font-light">
            <div className="text-[#4589ff]">
              Rally Insight built with IBM{" "}
              <span className="font-bold">watsonx</span>
            </div>
            <AiLabel color="#4589ff" />
          </div>
          <h3 className="mb-4">{title}</h3>
          <img src={imgUrl} alt="rally-highlight-img" className="w-full" />
          <div className="text-base leading-relaxed">{text}</div>
        </div>

        <div className="absolute inset-0 bg-gradient-to-t from-[#4589ff] to-transparent opacity-100"></div>
      </div>
    </>
  );
};
