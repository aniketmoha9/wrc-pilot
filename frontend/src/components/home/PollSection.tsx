import React, { useMemo, useState } from "react";
import { NewsListResponse, NewsResponse, NewsService } from "../../client";
import { AiLabel } from "@carbon/icons-react";
import { useQuery } from "@tanstack/react-query";
import { SkeletonPlaceholder } from "@carbon/react";

interface PollSectionProps {
  title?: string;
  newsItems?: Array<{
    id: string;
    title: string;
    description: string;
    href: string;
  }>;
}

type pollItemType = {
  drivers: string;
  teamName: string;
  votes: number;
};

export const PollSection: React.FC<PollSectionProps> = ({
  title = "Which team will win the next Rally?",
}) => {
  // Fetch news data from the backend
  const {
    data: newsData,
    isLoading,
    error,
  } = useQuery({
    queryKey: ["news"],
    queryFn: () => NewsService.getNews(),
    retry: 3,
    retryDelay: 1000,
  });

  // Transform the news data to match the expected format
  const newsItems = useMemo(() => {
    if (!newsData) return;

    const items = newsData.news;
    return items.map((item: NewsResponse) => ({
      id: item.id,
      title: item.title,
      description:
        (item.content?.length ?? 0) > 150
          ? `${item.content.substring(0, 150)}...`
          : (item.content ?? ""),
      href: `/news/${item.id}`,
    }));
  }, [newsData]); // recompute only when items reference changes

  const [pollItems, setPollItems] = useState<pollItemType[]>([
    { teamName: "Hyundai Shell Mobis", drivers: "Fourmaux & Coria", votes: 20 },
    { teamName: "Hyundai Shell Mobis", drivers: "Tänak & Järveoja", votes: 20 },
    { teamName: "Toyota Gazoo", drivers: "Evans & Martin", votes: 10 },
    { teamName: "Toyota Gazoo", drivers: "Katsuta & Johnston", votes: 30 },
    { teamName: "M-Sport Ford", drivers: "McErlean & Treacy", votes: 50 },
    { teamName: "M-Sport Ford", drivers: "Munster & Louka", votes: 50 },
  ]);

  const [votedIndex, setVotedIndex] = useState<number>();
  const [showVotes, setShowVotes] = useState(false);

  const incrementVote = (index: number) => {
    setPollItems((prev) =>
      prev.map((item, i) =>
        i === index ? { ...item, votes: item.votes + 1 } : item,
      ),
    );

    setVotedIndex(index);
    setShowVotes(true);
  };

  const getVotePercentage = (votes: number) => {
    const sum = pollItems.reduce((sum, item) => sum + item.votes, 0);
    const per = (votes / sum) * 100;
    return per.toFixed(0);
  };

  return (
    <div className="relative px-4 py-4">
      <div className="relative z-10 flex flex-col gap-4">
        <div className="flex justify-between font-light">
          <div className="text-[#4589ff]">
            Fan Poll built with IBM <span className="font-bold">watsonx</span>
          </div>
          <AiLabel color="#4589ff" />
        </div>
        <h3 className="mb-4">{title}</h3>
        {isLoading ? (
          <div className="relative">
            <SkeletonPlaceholder className="h-40 w-full" />
          </div>
        ) : error ? (
          <div className="px-3 py-4 sm:px-4 sm:py-6 md:py-8">
            {error.message}
          </div>
        ) : (
          <div className="flex flex-col px-4 py-4">
            {pollItems.map((item, index) => (
              <>
                <div key={`${item.drivers}-${index}`} className="relative">
                  <hr
                    className="border-t border-white"
                    key={`${item.drivers}-${index}-border`}
                  />
                  <div
                    key={`${item.drivers}-${index}-inner`}
                    className="relative z-10 pb-6 pt-6 transition active:scale-95"
                    onClick={showVotes ? undefined : () => incrementVote(index)}
                  >
                    <div className="flex justify-between">
                      <div>
                        <span
                          className="font-bold"
                          key={`${item.drivers}-${index}-span`}
                        >
                          {item.teamName} -{" "}
                        </span>
                        {item.drivers}
                      </div>
                      {showVotes && <div>{getVotePercentage(item.votes)}%</div>}
                    </div>
                  </div>
                  {showVotes && (
                    <div
                      className={`absolute inset-0 z-0 bg-[#002d9c] opacity-100`}
                      style={{
                        width: `${getVotePercentage(item.votes)}%`,
                        background: `${votedIndex === index ? "#0f62fe" : "#002d9c"}`,
                      }}
                    ></div>
                  )}
                </div>
              </>
            ))}
            <hr className="border-t border-white pb-4" />
          </div>
        )}
      </div>

      <div className="absolute inset-0 bg-gradient-to-t from-[#4589ff] to-transparent opacity-100"></div>
    </div>
  );
};
