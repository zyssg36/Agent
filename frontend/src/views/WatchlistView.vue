<template>
  <AppShell>
    <section class="watch-grid">
      <div class="glass-panel page-card">
        <div class="page-head">
          <h2>分组管理</h2>
          <el-button type="primary" @click="createGroup">新建分组</el-button>
        </div>
        <el-input v-model="groupName" placeholder="例如：高股息 / AI 主线 / 观察池" />
        <el-table :data="groups" style="margin-top: 16px">
          <el-table-column prop="name" label="分组" />
          <el-table-column label="股票数">
            <template #default="{ row }">{{ row.items.length }}</template>
          </el-table-column>
        </el-table>
      </div>

      <div class="glass-panel page-card">
        <div class="page-head">
          <h2>添加股票</h2>
          <el-button @click="loadGroups">刷新</el-button>
        </div>
        <el-select v-model="form.group_id" placeholder="选择分组" style="width: 100%">
          <el-option v-for="group in groups" :key="group.id" :label="group.name" :value="group.id" />
        </el-select>
        <el-input v-model="form.symbol" placeholder="股票代码" style="margin-top: 12px" />
        <el-input v-model="form.note" placeholder="备注" style="margin-top: 12px" />
        <el-button type="primary" style="margin-top: 12px" @click="createItem">添加到自选股</el-button>
      </div>
    </section>

    <section class="glass-panel page-card">
      <h2>自选股列表</h2>
      <div class="watch-groups">
        <div v-for="group in groups" :key="group.id" class="group-box">
          <h3>{{ group.name }}</h3>
          <el-tag v-for="item in group.items" :key="item.id" style="margin-right: 8px; margin-bottom: 8px">
            {{ item.symbol }}
          </el-tag>
        </div>
      </div>
    </section>
  </AppShell>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import client from "../api/client";
import AppShell from "../components/AppShell.vue";

const groups = ref([]);
const groupName = ref("重点观察");
const form = reactive({
  group_id: null,
  symbol: "600519.SH",
  note: "中长期跟踪"
});

async function loadGroups() {
  const { data } = await client.get("/watchlists");
  groups.value = data;
  if (!form.group_id && data.length) {
    form.group_id = data[0].id;
  }
}

async function createGroup() {
  await client.post("/watchlists/groups", { name: groupName.value });
  ElMessage.success("分组已创建");
  await loadGroups();
}

async function createItem() {
  await client.post("/watchlists/items", form);
  ElMessage.success("股票已加入自选");
  await loadGroups();
}

onMounted(loadGroups);
</script>

<style scoped>
.watch-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.page-card {
  padding: 24px;
}

.page-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.watch-groups {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
}

.group-box {
  padding: 16px;
  background: rgba(255, 255, 255, 0.7);
  border-radius: 18px;
}

@media (max-width: 960px) {
  .watch-grid {
    grid-template-columns: 1fr;
  }
}
</style>
