<template>
  <div class="login-page">
    <section class="login-card glass-panel">
      <div class="hero">
        <span class="tag">FastAPI + Vue 3 + Multi-Agent</span>
        <h1>面向证券分析的 Agentic 检索增强平台</h1>
        <p>覆盖权限、配置、检索、缓存、通知、选股、交易与报告导出的一体化工作台。</p>
      </div>
      <el-form @submit.prevent="handleLogin">
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" type="password" placeholder="密码" show-password />
        </el-form-item>
        <el-button type="primary" class="full-btn" @click="handleLogin">登录</el-button>
        <div class="hint">默认管理员：admin / Admin123!</div>
      </el-form>
    </section>
  </div>
</template>

<script setup>
import { reactive } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const router = useRouter();
const form = reactive({
  username: "admin",
  password: "Admin123!"
});

async function handleLogin() {
  try {
    await auth.login(form.username, form.password);
    router.push("/analysis");
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || "登录失败");
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
}

.login-card {
  width: min(960px, 100%);
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 28px;
  padding: 32px;
}

.hero h1 {
  margin: 14px 0;
  font-size: 42px;
  line-height: 1.1;
}

.hero p {
  color: var(--muted);
  font-size: 16px;
}

.tag {
  padding: 8px 12px;
  border-radius: 999px;
  background: var(--brand-soft);
  color: var(--brand);
  font-weight: 600;
}

.full-btn {
  width: 100%;
}

.hint {
  margin-top: 12px;
  color: var(--muted);
}

@media (max-width: 800px) {
  .login-card {
    grid-template-columns: 1fr;
  }

  .hero h1 {
    font-size: 30px;
  }
}
</style>
