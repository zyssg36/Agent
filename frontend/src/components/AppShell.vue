<template>
  <div class="shell">
    <aside class="sidebar glass-panel">
      <div class="brand">
        <div class="brand-mark">AI</div>
        <div>
          <div class="brand-title">证券智能体平台</div>
          <div class="brand-sub">Agentic + RAG + Quant</div>
        </div>
      </div>
      <el-menu :default-active="$route.path" router class="menu">
        <el-menu-item index="/analysis">分析工作台</el-menu-item>
        <el-menu-item index="/screener">智能选股</el-menu-item>
        <el-menu-item index="/watchlist">自选股</el-menu-item>
        <el-menu-item index="/trading">模拟交易</el-menu-item>
        <el-menu-item index="/config">配置中心</el-menu-item>
      </el-menu>
      <div class="profile glass-panel">
        <div class="profile-name">{{ auth.profile?.full_name || auth.profile?.username }}</div>
        <div class="profile-role">{{ auth.profile?.role || "未登录" }}</div>
        <el-button type="danger" plain @click="logout">退出登录</el-button>
      </div>
    </aside>
    <main class="content">
      <slot />
    </main>
  </div>
</template>

<script setup>
import { onMounted } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const router = useRouter();

onMounted(() => {
  if (!auth.profile) {
    auth.loadProfile();
  }
});

function logout() {
  auth.logout();
  router.push("/login");
}
</script>

<style scoped>
.shell {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 24px;
  min-height: 100vh;
  padding: 24px;
}

.sidebar {
  padding: 22px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.brand-mark {
  width: 54px;
  height: 54px;
  border-radius: 18px;
  display: grid;
  place-items: center;
  font-weight: 700;
  color: white;
  background: linear-gradient(135deg, #0f766e, #0ea5a4);
}

.brand-title {
  font-size: 20px;
  font-weight: 700;
}

.brand-sub {
  color: var(--muted);
  font-size: 13px;
}

.menu {
  border-right: none;
  background: transparent;
}

.profile {
  margin-top: auto;
  padding: 16px;
}

.profile-name {
  font-weight: 700;
}

.profile-role {
  color: var(--muted);
  margin: 6px 0 14px;
}

.content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

@media (max-width: 960px) {
  .shell {
    grid-template-columns: 1fr;
  }
}
</style>
