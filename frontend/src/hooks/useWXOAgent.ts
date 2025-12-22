import { useState, useEffect, useRef } from "react";

// Declare global variables for Orchestrate
declare global {
  interface Window {
    wxOConfiguration: any;
    wxoLoader: any;
  }
}

function wait(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export const useWXOAgent = () => {
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [initializing, setInitializing] = useState(false);
  const [isChatInitialized, setIsChatInitialized] = useState(false);
  const webChatInstanceRef = useRef<any>(null);

  const onChatLoad = async (instance: any) => {
    webChatInstanceRef.current = instance;

    instance.on("chat:ready", (event: any, instance: any) => {
      console.log("chat:ready", event);
    });
    instance.on("receive", (event: any) => {
      console.log("userDefinedResponse event");
      console.log("userDefinedResponse event", event?.message?.content[0].text);
      console.log(instance);
    });
    // wait init
    setIsChatInitialized(true);
    setInitializing(false);
    //instance.send({ input: { text: "What are my mortgage options?" } });
  };

  const initializeWatsonAssistant = () => {
    setInitializing(true);
    window.wxOConfiguration = {
      orchestrationID:
        "3acd93c0d7f54b1284034c353b66f7e1_31654835-2bee-4172-8caf-70f469d81414",
      hostURL: "https://eu-de.watson-orchestrate.cloud.ibm.com",
      showLauncher: false,
      crn: "crn:v1:bluemix:public:watsonx-orchestrate:eu-de:a/3acd93c0d7f54b1284034c353b66f7e1:31654835-2bee-4172-8caf-70f469d81414::",
      deploymentPlatform: "ibmcloud",
      chatOptions: {
        agentId: "43b1c64a-cf85-4f74-8b43-32667662004d",
        agentEnvironmentId: "3e45bd0e-8af2-446c-a15e-0db900573a46",
        onLoad: onChatLoad,
      },
      style: {
        headerColor: "#161616",
      },
      layout: {
        form: "custom",
        customElement: document.getElementById("rally-coach-wxo-container"),
        showOrchestrateHeader: false, // Hide default header
      },
    };
    // Load Watson script
    const script = document.createElement("script");
    script.src = `https://eu-de.watson-orchestrate.cloud.ibm.com/wxochat/wxoLoader.js?embed=true`;
    script.addEventListener("load", function () {
      if (window.wxoLoader) {
        window.wxoLoader.init();
      }
    });
    document.head.appendChild(script);
  };

  useEffect(() => {
    if (isChatOpen) {
      window.scrollTo(0, 0);
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "auto";
    }
  }, [isChatOpen]);

  useEffect(() => {
    if (isChatOpen && !isChatInitialized && !initializing) {
      initializeWatsonAssistant();
    }
  }, [isChatOpen]);

  return {
    isChatOpen,
    setIsChatOpen,
    isChatInitialized,
  };
};
