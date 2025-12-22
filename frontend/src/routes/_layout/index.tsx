import { createFileRoute } from "@tanstack/react-router";
import { HeroSection } from "../../components/home/HeroSection";
import { NewsSection } from "../../components/home/NewsSection";
import { PollSection } from "../../components/home/PollSection";
import { HighlightSection } from "@/components/home/HighlightSection.tsx";
import { Button } from "@carbon/react";
import { Calendar, ChatBot, Analytics, Trophy } from "@carbon/icons-react";
import { RallyInsightSection } from "@/components/home/RallyInsightSection.tsx";
import { RallyInsight } from "@/components/rally/fragments/rallyInsight.tsx";

export const Route = createFileRoute("/_layout/")({
  component: Dashboard,
});

function Dashboard() {
  // const [activePath] = useState("/");

  return (
    <div className="relative flex flex-col gap-[40px]">
      <HeroSection />
      <NewsSection title="Latest News" />
      <RallyInsight
        className="pt-0"
        title="News Summary built with IBM "
        text="Hyundai is intensifying asphalt prep for the Central European Rally, with Neuville at his home East Belgian Rally, Fourmaux in Croatia, and Tänak testing. Former boss Andrea Adamo recounted how his will to win lured Tänak from Toyota in 2020. Fourmaux also swapped his WRC car for a Formula E machine in a Hankook crossover with Günther, highlighting the tyre brand’s dual championship role. In a strategic move after Tänak’s Chile engine failure, Hyundai dropped him from manufacturer points nomination for the final three rounds — Central Europe, Japan, and Saudi Arabia — to equip him with a fresh engine for his drivers’ title fight, leaving Neuville and Fourmaux to score for the team."
      ></RallyInsight>
      <div className="pl-4 pr-4">
        <Button
          renderIcon={ChatBot}
          kind="tertiary"
          className="w-full max-w-full"
          href={"/rallyCoach"}
        >
          Ask the Rally coach for more Rally insights!
        </Button>
      </div>

      <PollSection />

      <div className="px-4 py-4">
        <Button
          renderIcon={Calendar}
          kind="tertiary"
          className="w-full max-w-full"
          href={"/rallyCalendar"}
        >
          Upcoming Rally Schedule
        </Button>
      </div>

      <HighlightSection />

      <div className="pl-4 pr-4">
        <Button
          renderIcon={Analytics}
          kind="tertiary"
          className="w-full max-w-full"
          href={"/rallyAnalysis"}
        >
          Driver's Deep Dive & Rally Analysis
        </Button>
      </div>

      <RallyInsightSection
        title={"Ogier Wins Historic First WRC Rally in Paraguay"}
        imgUrl={"/assets/images/rally-insight-ogier.png"}
        text={
          "Sébastien Ogier claimed victory at the inaugural Rally del Paraguay 2025, mastering the red-earth gravel stages and securing a Toyota one-two finish ahead of Elfyn Evans. Thierry Neuville completed the podium, while the debut event drew huge local crowds and marked Paraguay’s successful entry onto the global WRC calendar."
        }
      />

      <div className="pl-4 pr-4">
        <Button
          renderIcon={Trophy}
          kind="tertiary"
          className="w-full max-w-full"
        >
          Full Rally Results
        </Button>
      </div>

      <img
        src="/assets/images/adbanner.png"
        alt="adbanner"
        className="w-full pl-4 pr-4"
      />

      <h3 className="pl-4 pr-4">Partners</h3>

      <img
        src="/assets/images/partners.png"
        alt="partners"
        className="w-full pl-4 pr-4"
      />
    </div>
  );
}
