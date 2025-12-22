import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
// import AiLabel from "wherever/your/AiLabel/is"; // make sure this import is correct
import {
    AiLabel,
} from '@carbon/icons-react';

export type RallyInsightProps = {
    title: string;
    text: string;
    /**
     * Max visible lines per breakpoint before "Show more" appears.
     * Provide any subset; unspecified breakpoints fall back to the last defined.
     */
    linesPerBreakpoint?: {
        base?: number; // <640px
        sm?: number;   // ≥640px
        md?: number;   // ≥768px
        lg?: number;   // ≥1024px
        xl?: number;   // ≥1280px
    };
    className?: string;
    /** Optional: override the accent color */
    accentHex?: string; // e.g. "#4589ff"
};

export const RallyInsight: React.FC<RallyInsightProps> = ({
    title,
    text,
    linesPerBreakpoint,
    className = "",
    accentHex = "#4589ff",
}) => {
    // Default thresholds (rows) per breakpoint
    const config = {
        base: 4,
        sm: 5,
        md: 6,
        lg: 8,
        xl: 10,
        ...linesPerBreakpoint,
    };

    // Track current breakpoint to pick the proper line limit
    const getCurrentLines = useCallback(() => {
        if (typeof window === "undefined") return config.base;
        // Match Tailwind’s default breakpoints
        const xl = window.matchMedia("(min-width: 1280px)").matches;
        const lg = window.matchMedia("(min-width: 1024px)").matches;
        const md = window.matchMedia("(min-width: 768px)").matches;
        const sm = window.matchMedia("(min-width: 640px)").matches;
        if (xl) return config.xl ?? config.lg ?? config.md ?? config.sm ?? config.base;
        if (lg) return config.lg ?? config.md ?? config.sm ?? config.base;
        if (md) return config.md ?? config.sm ?? config.base;
        if (sm) return config.sm ?? config.base;
        return config.base;
    }, [config]);

    const [maxLines, setMaxLines] = useState<number>(getCurrentLines);
    const [isExpanded, setIsExpanded] = useState(false);
    const [isOverflowing, setIsOverflowing] = useState(false);

    const contentRef = useRef<HTMLParagraphElement | null>(null);
    const measure = useCallback(() => {
        const el = contentRef.current;
        if (!el) return;

        // Compute one line height using computed styles
        const styles = window.getComputedStyle(el);
        const lineHeightPx =
            parseFloat(styles.lineHeight) ||
            parseFloat(styles.fontSize) * 1.4; // fallback

        // Real content height
        const fullHeight = el.scrollHeight;

        // Height threshold for the configured number of lines
        const threshold = Math.ceil(lineHeightPx * maxLines + 1); // +1 to be forgiving

        setIsOverflowing(fullHeight > threshold);
    }, [maxLines]);

    // Recalculate on mount, text changes, expand/collapse, or viewport changes
    useEffect(() => {
        const handleResize = () => {
            const newLines = getCurrentLines();
            setMaxLines(newLines);
        };

        // Resize observer for font changes / container width changes
        const ro =
            typeof ResizeObserver !== "undefined"
                ? new ResizeObserver(() => {
                    // If the container width changes, re-measure
                    measure();
                })
                : null;

        // Observe the content block
        if (contentRef.current && ro) ro.observe(contentRef.current);

        window.addEventListener("resize", handleResize);

        // Initial runs
        handleResize();
        // Small delay lets fonts/layout settle before measuring
        const id = window.setTimeout(measure, 0);

        return () => {
            window.removeEventListener("resize", handleResize);
            if (ro && contentRef.current) ro.unobserve(contentRef.current);
            window.clearTimeout(id);
        };
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [text]); // if text changes, recompute

    useEffect(() => {
        // Re-measure when maxLines or expansion changes
        if (!isExpanded) measure();
    }, [maxLines, isExpanded, measure]);

    // Compute a clamped max-height in px when collapsed
    const clampStyle = useMemo(() => {
        if (isExpanded) return {};
        // We’ll set maxHeight using the computed line-height via CSS var approach
        return {
            // We’ll fall back if the CSS var isn’t applied; JS measurement still governs button visibility
            // but this helps keep the visual clamp crisp.
            WebkitMaskImage:
                isOverflowing && !isExpanded
                    ? "linear-gradient(to bottom, black 70%, transparent 100%)"
                    : undefined,
            maskImage:
                isOverflowing && !isExpanded
                    ? "linear-gradient(to bottom, black 70%, transparent 100%)"
                    : undefined,
        } as React.CSSProperties;
    }, [isExpanded, isOverflowing]);

    return (
        <div className={`pt-5 w-full ${className}`}>
            <div className="relative px-4 py-4">
                <div className="relative z-10 flex flex-col gap-4">
                    <div className="flex justify-between font-light">
                        <div className="text-[#4589ff]">
                            {title || "Rally Insight built with IBM "}
                            <span className="font-bold">watsonx</span>
                        </div>
                        {/* Ensure AiLabel is available in your project */}
                        <AiLabel color={accentHex} />
                    </div>

                    {/* Text block */}
                    <p
                        ref={contentRef}
                        className="text-base leading-relaxed"
                        style={{
                            // Accent as CSS variable for easy theming
                            // @ts-ignore – CSS custom prop is fine
                            "--accent": accentHex,
                            // This CSS supports smooth clamping visuals; real overflow logic is JS-based
                            display: "-webkit-box",
                            WebkitBoxOrient: "vertical",
                            overflow: "hidden",
                            WebkitLineClamp: isExpanded ? "unset" : String(maxLines),
                            ...clampStyle,
                        }}
                        aria-expanded={isExpanded}
                    >
                        {text}
                    </p>

                    {/* Show more/less */}
                    {isOverflowing && (
                        <div className="mt-1">
                            <button
                                type="button"
                                onClick={() => setIsExpanded((v) => !v)}
                                className="text-sm underline underline-offset-4 hover:no-underline focus:outline-none focus:ring-2 focus:ring-offset-2  px-1"
                                style={{ color: accentHex }}
                                aria-controls="rally-insight-text"
                                aria-label={isExpanded ? "Show less" : "Show more"}
                            >
                                {isExpanded ? "Show less" : "Show more"}
                            </button>
                        </div>
                    )}
                </div>

                {/* Background gradient */}
                <div
                    className="absolute inset-0 pointer-events-none opacity-100"
                    style={{
                        background: `linear-gradient(to top, ${accentHex}aa, transparent 80%)`,
                    }}
                />
            </div>
        </div>
    );
};
