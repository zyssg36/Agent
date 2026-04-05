<template>
  <AppShell>
    <section class="glass-panel page-card" v-if="detail">
      <div class="detail-head">
        <div>
          <div class="eyebrow">个股详情页</div>
          <h2>{{ detail.symbol }} / {{ detail.name }}</h2>
        </div>
        <div class="price-box">
          <div class="price">{{ detail.price }}</div>
          <div :class="detail.change_pct >= 0 ? 'up' : 'down'">{{ detail.change_pct }}%</div>
        </div>
      </div>

      <el-row :gutter="20">
        <el-col :span="8"><div class="metric">PE {{ detail.pe }}</div></el-col>
        <el-col :span="8"><div class="metric">PB {{ detail.pb }}</div></el-col>
        <el-col :span="8"><div class="metric">ROE {{ detail.roe }}</div></el-col>
      </el-row>

      <h3>新闻舆情</h3>
      <el-timeline>
        <el-timeline-item v-for="item in detail.news" :key="item">{{ item }}</el-timeline-item>
      </el-timeline>

      <h3>历史分析记录</h3>
      <el-table :data="detail.historical_analysis">
        <el-table-column prop="request_id" label="请求 ID" />
        <el-table-column prop="question" label="问题" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" />
      </el-table>
    </section>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from "vue";
import client from "../api/client";
import AppShell from "../components/AppShell.vue";

const props = defineProps({
  symbol: {
    type: String,
    required: true
  }
});

const detail = ref(null);

async function loadDetail() {
  const { data } = await client.get(`/stocks/${props.symbol}`);
  detail.value = data;
}

onMounted(loadDetail);
</script>

<style scoped>
.page-card {
  padding: 24px;
}

.detail-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.eyebrow {
  color: var(--brand);
  font-weight: 700;
}

.price-box {
  text-align: right;
}

.price {
  font-size: 36px;
  font-weight: 700;
}

.up {
  color: #15803d;
}

.down {
  color: var(--danger);
}

.metric {
  padding: 18px;
  margin: 18px 0;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.65);
  font-size: 20px;
  font-weight: 700;
}
</style>
