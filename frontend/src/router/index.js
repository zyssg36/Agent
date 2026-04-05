import { createRouter, createWebHistory } from "vue-router";

import AnalysisView from "../views/AnalysisView.vue";
import ConfigCenterView from "../views/ConfigCenterView.vue";
import LoginView from "../views/LoginView.vue";
import ScreenerView from "../views/ScreenerView.vue";
import StockDetailView from "../views/StockDetailView.vue";
import TradingView from "../views/TradingView.vue";
import WatchlistView from "../views/WatchlistView.vue";

const routes = [
  { path: "/login", component: LoginView },
  { path: "/", redirect: "/analysis" },
  { path: "/analysis", component: AnalysisView },
  { path: "/screener", component: ScreenerView },
  { path: "/watchlist", component: WatchlistView },
  { path: "/trading", component: TradingView },
  { path: "/config", component: ConfigCenterView },
  { path: "/stocks/:symbol", component: StockDetailView, props: true }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach((to) => {
  const token = localStorage.getItem("agent_token");
  if (to.path !== "/login" && !token) {
    return "/login";
  }
  return true;
});

export default router;
