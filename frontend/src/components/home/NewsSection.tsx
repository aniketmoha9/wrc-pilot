import React, { useMemo } from "react";
import { NewsCard } from "./NewsCard";
import { NewsListResponse, NewsItem, NewsService } from "@/client";
import { SkeletonPlaceholder } from "@carbon/react";
import { useQuery } from "@tanstack/react-query";
import "./styles/NewsSection.scss";

interface NewsSectionProps {
  title?: string;
}

export const NewsSection: React.FC<NewsSectionProps> = ({
  title = "Latest News",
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

  return (
    <div className="flex flex-col gap-6 pl-4 pr-4">
      <h3>{title}</h3>
      {isLoading ? (
        <div>
          <SkeletonPlaceholder className="h-40 w-full" />
        </div>
      ) : error ? (
        <div className="px-3 py-4 sm:px-4 sm:py-6 md:py-8">
          <h3 className="mb-4 text-2xl font-bold sm:mb-6 sm:text-3xl">
            Latest News
          </h3>
          <div className="rounded-md border border-red-200 bg-red-50 p-4">
            <h3 className="text-sm font-medium text-red-800">
              Failed to load news
            </h3>
            <p className="mt-2 text-sm text-red-700">
              Unable to fetch news data from the server. Please try again later.
            </p>
          </div>
        </div>
      ) : (
        <div className="hide-scrollbar flex h-40 space-x-4 overflow-x-auto scroll-smooth">
          {newsData.news!.map((news: NewsItem) => (
            <NewsCard news={news} />
          ))}
        </div>
      )}
    </div>
  );
};
