import React from "react";
import { ClickableTile, IconButton } from "@carbon/react";
import { Renew } from "@carbon/icons-react";

import { NewsItem } from "@/client";

interface NewsCardProps {
  news?: NewsItem;
  onRefresh?: () => void;
}

export const NewsCard: React.FC<NewsCardProps> = ({
  news,
  onRefresh,
}) => {
  return (
    <div className="flex h-full w-[400px] flex-shrink-0 items-center space-x-4">
      <img
        src={news?.image_url}
        alt="news-img"
        className="h-full w-1/3 object-cover rounded"
      />
      <h4>{news.title}</h4>
    </div>
  );
};
