import React, { useState, useEffect } from "react";
import {
    Tile,
    AspectRatio,
    Tag,
    Link
} from "@carbon/react";
import { VideoPlayer } from "@carbon/icons-react";

type ViedoListProps = {
    videos: string | null;
};

function VideoList({ videos }: ViedoListProps) {
    // Reale Daten + Quelle je Video

    const [videoList, setVideoList] = useState<Array<any>>([]);

    useEffect(() => {
        if (!videos) return;

        console.log(videos);
        const re = /^(?:https?:\/\/)?(?:www\.)?(?:youtube\.com\/(?:watch\?[^#]*?v=|embed\/|v\/|shorts\/)|youtu\.be\/)([A-Za-z0-9_-]{11})/;
        const data = JSON.parse(videos);
        ids = data.map(v => v.match(re))
        setVideoList(Array<string>(data))
    }, [videos]);

    return (
        <div className="pt-3">
            <Tile className="padding-top-3">
                {/* Header mit Video-Player Icon */}
                <div
                    className="cds--heading-04 cds--mb-4"
                    style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}
                >
                    <VideoPlayer size={24} />
                    <span>Highlighted Shots</span>
                </div>

                {/* Horizontale Scroll-Leiste (eine Zeile, ohne sichtbaren Scrollbar) */}
                <div
                    className="video-strip"
                    style={{
                        display: "flex",
                        gap: "0.75rem",
                        overflowX: "auto",
                        paddingBottom: "0.25rem",
                        scrollSnapType: "x proximity",
                        scrollbarWidth: "none",       // Firefox
                        msOverflowStyle: "none",      // IE/Edge
                    }}
                >
                    {/* WebKit Scrollbar ausblenden */}
                    <style>{`
            .video-strip::-webkit-scrollbar { display: none; }
          `}</style>
                    {Array.isArray(videoList) && (
                        <>
                            {videoList.map((v) => (
                                <Tile
                                    key={v}
                                    style={{
                                        flex: "0 0 auto",
                                        width: 320,
                                        scrollSnapAlign: "start",
                                    }}
                                >
                                    {/* 16:9 Embed */}
                                    <AspectRatio ratio="16x9">
                                        <iframe
                                            src={v}
                                            style={{
                                                position: "absolute",
                                                inset: 0,
                                                width: "100%",
                                                height: "100%",
                                                border: 0,
                                                borderRadius: "0.25rem",
                                            }}
                                            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                                            allowFullScreen
                                            loading="lazy"
                                        />
                                    </AspectRatio>

                                    {/* Titel */}
                                    <div
                                        className="cds--label-01"
                                        style={{ marginTop: "0.5rem", fontWeight: 600 }}
                                    >
                                        {v.title}
                                    </div>

                                    {/* Quelle als Tag unter dem Video */}
                                    <div style={{ marginTop: "0.25rem" }}>
                                        <Tag type="cool-gray">
                                            <Link href={v.sourceUrl} target="_blank" rel="noreferrer">
                                                {v.sourceName}
                                            </Link>
                                        </Tag>
                                    </div>
                                </Tile>
                            ))}
                        </>
                    )}
                </div>
            </Tile>
        </div>
    );
}

export default VideoList;