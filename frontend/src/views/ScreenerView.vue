<template>
  <AppShell>
    <section class="glass-panel page-card">
      <div class="page-head">
        <div>
          <div class="eyebrow">智能股票筛选</div>
          <h2>多维因子打分与排序</h2>
        </div>
        <el-button type="primary" @click="runScreener">运行筛选</el-button>
      </div>
      <el-table :data="rows">
        <el-table-column prop="symbol" label="代码">
          <template #default="{ row }">
            <router-link :to="`/stocks/${row.symbol}`">{{ row.symbol }}</router-link>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="score" label="综合得分" />
        <el-table-column label="指标">
          <template #default="{ row }">
            PE {{ row.metrics.pe }} / ROE {{ row.metrics.roe }} / 动量 {{ row.metrics.momentum }}
          </template>
        </el-table-column>
      </el-table>
    </section>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from "vue";
import client from "../api/client";
import AppShell from "../components/AppShell.vue";

const rows = ref([]);

async function runScreener() {
  const { data } = await client.post("/screener/run", {
    factors: ["pe", "roe", "momentum", "volume"],
    top_k: 10
  });
  rows.value = data;
}

onMounted(runScreener);
</script>

<style scoped>
.page-card {
  padding: 24px;
}

.page-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 18px;
}

.eyebrow {
  color: var(--brand);
  font-weight: 700;
}
</style>
