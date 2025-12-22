import { Modal, Button, Grid, Column } from '@carbon/react';
import { Launch } from '@carbon/icons-react';

interface JoinLiveRallyModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export function JoinLiveRallyModal({ isOpen, onClose }: JoinLiveRallyModalProps) {
  const handleGetTickets = () => {
    // TODO: Implement ticket booking functionality
    console.log("Get tickets clicked");
    onClose();
  };

  const handleOfficialWebsite = () => {
    // TODO: Open official CER website
    window.open('https://www.fia.com/rally', '_blank');
  };

  return (
    <Modal
      open={isOpen}
      onRequestClose={onClose}
      modalHeading="WRC Central European Rally"
      primaryButtonText="Get your Tickets!"
      secondaryButtonText="Cancel"
      onRequestSubmit={handleGetTickets}
      size="md"
    >
      <Grid>
        <Column lg={16} md={8} sm={4}>
          <div className="mb-6">
            <div className="flex items-center gap-2 mb-4">
              <span className="text-2xl">🇪🇺</span>
              <h3 className="text-xl font-semibold">WRC Central European Rally</h3>
            </div>
            <p className="text-gray-600 mb-4">22 - 26 JAN 2025</p>

            {/* Rally Track Image Placeholder */}
            <div className="bg-blue-600 rounded-lg p-6 mb-6 text-center">
              <div className="bg-blue-500 rounded-lg p-8 mb-4">
                <div className="text-white text-lg font-medium mb-2">
                  CENTRAL EUROPEAN RALLY
                </div>
                <div className="text-blue-200 text-sm mb-4">
                  Interactive Rally Track Map
                </div>
                {/* Simplified track representation */}
                <div className="relative h-32 bg-blue-400 rounded-lg flex items-center justify-center">
                  <div className="text-white text-sm">
                    🏁 START OF SPECIAL STAGE<br />
                    🚗 LIVE CONTROL<br />
                    ⏱️ TIME CONTROL FOLLOWS
                  </div>
                </div>
              </div>
            </div>

            <Button
              kind="primary"
              size="lg"
              className="w-full mb-4"
              onClick={handleGetTickets}
            >
              Get your Tickets!
            </Button>

            <Button
              kind="ghost"
              size="md"
              className="w-full"
              renderIcon={Launch}
              onClick={handleOfficialWebsite}
            >
              Official CER website
            </Button>
          </div>
        </Column>
      </Grid>
    </Modal>
  );
}
