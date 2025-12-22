import { AiLabel } from "@carbon/icons-react";

type NewsSummarySectionType = {
  text: string;
};

export const NewsSummarySection = ({ text }: NewsSummarySectionType) => {
  return (
    <>
      <div className="relative px-4 py-4">
        <div className="relative z-10 flex flex-col gap-4">
          <div className="flex justify-between font-light">
            <div className="text-[#4589ff]">
              News Summary built with IBM{" "}
              <span className="font-bold">watsonx</span>
            </div>
            <AiLabel color="#4589ff" />
          </div>
          <h4>{text}</h4>
        </div>

        <div className="absolute inset-0 bg-gradient-to-t from-[#4589ff] to-transparent opacity-100"></div>
      </div>
    </>
  );
};
