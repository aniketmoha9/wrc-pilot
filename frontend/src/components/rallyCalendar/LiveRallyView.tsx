import { Grid, Column } from '@carbon/react';

interface LiveRallyViewProps {
  onGetTickets?: () => void;
  onVisitWebsite?: () => void;
}

export function LiveRallyView(_props: LiveRallyViewProps) {
  return (
    <Grid>
      <Column lg={16} md={8} sm={4}>
        <div className="min-h-96 flex items-center justify-center">
          <div className="text-center opacity-50">
            <p>Join a Live Rally content coming soon...</p>
          </div>
        </div>
      </Column>
    </Grid>
  );
}
