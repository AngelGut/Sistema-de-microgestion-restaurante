import { AppProvider } from '../../context/AppContext';
import { TabletLayout } from '../Layout/TabletLayout';
import { MesasRoutes } from './MesasRoutes';

export function Tablet() {
  return (
    <AppProvider>
      <TabletLayout>
        <MesasRoutes />
      </TabletLayout>
    </AppProvider>
  );
}

export default Tablet;
