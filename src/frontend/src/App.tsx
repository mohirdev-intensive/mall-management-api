import { Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { RequireAuth } from './components/RequireAuth'
import { Empty } from './components/ui'
import { useLang } from './lib/lang'
import { LoginPage, ProfilePage, RegisterPage, ResetPage, ResetPasswordPage, VerifyEmailPage, VerifyPage } from './pages/AuthPages'
import { CartPage } from './pages/CartPage'
import { HomePage } from './pages/HomePage'
import { ItemPage } from './pages/ItemPage'
import { MapPage } from './pages/MapPage'
import { OrderPage, OrdersPage } from './pages/OrdersPages'
import { PromotionsPage } from './pages/PromotionsPage'
import { ShopPage } from './pages/ShopPage'
import { ShopsPage } from './pages/ShopsPage'

function NotFound() {
  const { t } = useLang()
  return <Empty>{t('notFound')}</Empty>
}

export function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<HomePage />} />
        <Route path="shops" element={<ShopsPage />} />
        <Route path="shops/:slug" element={<ShopPage />} />
        <Route path="items/:id" element={<ItemPage />} />
        <Route path="map" element={<MapPage />} />
        <Route path="promotions" element={<PromotionsPage />} />
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />
        <Route path="verify" element={<VerifyPage />} />
        <Route path="verify-email" element={<VerifyEmailPage />} />
        <Route path="reset" element={<ResetPage />} />
        <Route path="reset-password" element={<ResetPasswordPage />} />
        <Route path="profile" element={<RequireAuth><ProfilePage /></RequireAuth>} />
        <Route path="cart" element={<RequireAuth buyer><CartPage /></RequireAuth>} />
        <Route path="orders" element={<RequireAuth buyer><OrdersPage /></RequireAuth>} />
        <Route path="orders/:id" element={<RequireAuth buyer><OrderPage /></RequireAuth>} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  )
}
