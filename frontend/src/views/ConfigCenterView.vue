<template>
  <AppShell>
    <section class="glass-panel page-card">
      <div class="page-head">
        <div>
          <div class="eyebrow">配置管理中心</div>
          <h2>模型供应商、数据源与系统参数</h2>
        </div>
        <el-button @click="loadOverview">刷新</el-button>
      </div>
      <el-row :gutter="20">
        <el-col :span="8">
          <h3>LLM 供应商</h3>
          <el-table :data="overview.providers || []">
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="endpoint" label="地址" show-overflow-tooltip />
          </el-table>
        </el-col>
        <el-col :span="8">
          <h3>数据源</h3>
          <el-table :data="overview.data_sources || []">
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="sync_policy" label="同步策略" />
          </el-table>
        </el-col>
        <el-col :span="8">
          <h3>系统设置</h3>
          <el-table :data="overview.system_settings || []">
            <el-table-column prop="setting_key" label="键" />
            <el-table-column prop="setting_value" label="值" />
          </el-table>
        </el-col>
      </el-row>
    </section>

    <section class="config-grid">
      <div class="glass-panel page-card">
        <h3>新增供应商</h3>
        <el-input v-model="provider.name" placeholder="名称" />
        <el-input v-model="provider.endpoint" placeholder="Endpoint" style="margin-top: 12px" />
        <el-input v-model="provider.api_key_hint" placeholder="API Key 环境变量名" style="margin-top: 12px" />
        <el-button type="primary" style="margin-top: 12px" @click="saveProvider">保存供应商</el-button>
      </div>

      <div class="glass-panel page-card">
        <h3>新增数据源</h3>
        <el-input v-model="datasource.name" placeholder="名称" />
        <el-input v-model="datasource.auth_key" placeholder="Token 环境变量名" style="margin-top: 12px" />
        <el-button type="primary" style="margin-top: 12px" @click="saveDatasource">保存数据源</el-button>
      </div>

      <div class="glass-panel page-card">
        <h3>系统参数</h3>
        <el-input v-model="setting.setting_key" placeholder="键" />
        <el-input v-model="setting.setting_value" placeholder="值" style="margin-top: 12px" />
        <el-button type="primary" style="margin-top: 12px" @click="saveSetting">保存设置</el-button>
      </div>
    </section>

    <section class="config-grid" style="margin-top: 20px">
      <div class="glass-panel page-card">
        <h3>用户与角色</h3>
        <el-select v-model="roleForm.username" placeholder="选择用户" style="width: 100%; margin-bottom: 12px">
          <el-option v-for="item in users" :key="item.username" :label="item.username" :value="item.username" />
        </el-select>
        <el-select v-model="roleForm.role" placeholder="选择角色" style="width: 100%; margin-bottom: 12px">
          <el-option label="admin" value="admin" />
          <el-option label="analyst" value="analyst" />
          <el-option label="trader" value="trader" />
          <el-option label="viewer" value="viewer" />
        </el-select>
        <el-switch v-model="roleForm.is_active" active-text="启用账户" style="margin-bottom: 12px" />
        <div>
          <el-button type="primary" @click="updateRole">更新角色</el-button>
        </div>
        <el-table :data="users">
          <el-table-column prop="username" label="用户名" />
          <el-table-column prop="role" label="角色" />
          <el-table-column prop="is_active" label="状态">
            <template #default="{ row }">{{ row.is_active ? "启用" : "停用" }}</template>
          </el-table-column>
        </el-table>
      </div>

      <div class="glass-panel page-card" style="grid-column: span 2">
        <h3>审计日志</h3>
        <el-table :data="auditLogs">
          <el-table-column prop="username" label="用户" />
          <el-table-column prop="action" label="动作" />
          <el-table-column prop="resource" label="资源" />
          <el-table-column prop="detail" label="详情" show-overflow-tooltip />
        </el-table>
      </div>
    </section>

    <section class="config-grid" style="margin-top: 20px">
      <div class="glass-panel page-card">
        <h3>缓存状态</h3>
        <div class="stat-line">内存缓存：{{ cacheStats.memory_entries || 0 }}</div>
        <div class="stat-line">文件缓存：{{ cacheStats.file_entries || 0 }}</div>
        <div class="stat-line">层级：{{ (cacheStats.levels || []).join(" / ") }}</div>
        <el-button style="margin-top: 12px" @click="loadCacheStats">刷新缓存状态</el-button>
      </div>

      <div class="glass-panel page-card">
        <h3>多数据源同步</h3>
        <p>{{ syncInfo.message || "尚未触发同步" }}</p>
        <el-button type="primary" @click="triggerSync">立即同步</el-button>
      </div>
    </section>
  </AppShell>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import client from "../api/client";
import AppShell from "../components/AppShell.vue";

const overview = ref({});
const users = ref([]);
const auditLogs = ref([]);
const cacheStats = ref({});
const syncInfo = ref({});
const provider = reactive({
  name: "Moonshot",
  endpoint: "https://api.moonshot.cn/v1",
  api_key_hint: "MOONSHOT_API_KEY",
  models: [{ name: "moonshot-v1-128k", strength: "long-context" }],
  enabled: true
});
const datasource = reactive({
  name: "WindMock",
  category: "market",
  auth_key: "WIND_TOKEN",
  enabled: true,
  sync_policy: "hourly"
});
const setting = reactive({
  setting_key: "reflection_loops",
  setting_value: "2"
});
const roleForm = reactive({
  username: "",
  role: "analyst",
  is_active: true
});

async function loadOverview() {
  const { data } = await client.get("/config/overview");
  overview.value = data;
  const userResponse = await client.get("/users");
  users.value = userResponse.data;
  if (!roleForm.username && users.value.length) {
    roleForm.username = users.value[0].username;
    roleForm.role = users.value[0].role;
    roleForm.is_active = users.value[0].is_active;
  }
  const logResponse = await client.get("/system/audit");
  auditLogs.value = logResponse.data;
  await loadCacheStats();
}

async function saveProvider() {
  await client.post("/config/providers", provider);
  ElMessage.success("供应商已保存");
  await loadOverview();
}

async function saveDatasource() {
  await client.post("/config/datasources", datasource);
  ElMessage.success("数据源已保存");
  await loadOverview();
}

async function saveSetting() {
  await client.post("/config/settings", setting);
  ElMessage.success("系统设置已保存");
  await loadOverview();
}

async function updateRole() {
  await client.put(`/users/${roleForm.username}`, {
    role: roleForm.role,
    is_active: roleForm.is_active
  });
  ElMessage.success("用户角色已更新");
  await loadOverview();
}

async function loadCacheStats() {
  const { data } = await client.get("/system/cache");
  cacheStats.value = data;
}

async function triggerSync() {
  const { data } = await client.get("/system/datasource-sync");
  syncInfo.value = data;
  ElMessage.success("数据源同步已触发");
}

onMounted(loadOverview);
</script>

<style scoped>
.page-card {
  padding: 24px;
}

.page-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.config-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.eyebrow {
  color: var(--brand);
  font-weight: 700;
}

.stat-line {
  margin-bottom: 10px;
  color: var(--muted);
}

@media (max-width: 960px) {
  .config-grid {
    grid-template-columns: 1fr;
  }
}
</style>
