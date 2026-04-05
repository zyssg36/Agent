<template>
  <AppShell>
    <section class="trade-grid">
      <div class="glass-panel page-card">
        <div class="eyebrow">模拟交易系统</div>
        <h2>虚拟环境验证策略效果</h2>
        <el-form label-position="top">
          <el-form-item label="股票代码">
            <el-input v-model="form.symbol" />
          </el-form-item>
          <el-form-item label="方向">
            <el-select v-model="form.side" style="width: 100%">
              <el-option label="买入" value="buy" />
              <el-option label="卖出" value="sell" />
            </el-select>
          </el-form-item>
          <el-form-item label="数量">
            <el-input-number v-model="form.quantity" :min="1" :step="100" />
          </el-form-item>
          <el-form-item label="价格">
            <el-input-number v-model="form.price" :min="0" :step="0.1" />
          </el-form-item>
          <el-button type="primary" @click="placeOrder">提交虚拟订单</el-button>
        </el-form>
      </div>

      <div class="glass-panel page-card">
        <div class="eyebrow">组合总览</div>
        <h2>现金与持仓</h2>
        <div class="cash">可用现金：{{ portfolio.cash }}</div>
        <el-table :data="portfolio.positions || []">
          <el-table-column prop="symbol" label="代码" />
          <el-table-column prop="quantity" label="数量" />
          <el-table-column prop="average_cost" label="成本价" />
        </el-table>
      </div>
    </section>

    <section class="glass-panel page-card">
      <h2>最近订单</h2>
      <el-table :data="portfolio.orders || []">
        <el-table-column prop="symbol" label="代码" />
        <el-table-column prop="side" label="方向" />
        <el-table-column prop="quantity" label="数量" />
        <el-table-column prop="price" label="价格" />
        <el-table-column prop="status" label="状态" />
      </el-table>
    </section>
  </AppShell>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import client from "../api/client";
import AppShell from "../components/AppShell.vue";

const portfolio = ref({});
const form = reactive({
  symbol: "600519.SH",
  side: "buy",
  quantity: 100,
  price: 128
});

async function loadPortfolio() {
  const { data } = await client.get("/trading/portfolio");
  portfolio.value = data;
}

async function placeOrder() {
  await client.post("/trading/orders", form);
  ElMessage.success("虚拟订单已成交");
  await loadPortfolio();
}

onMounted(loadPortfolio);
</script>

<style scoped>
.trade-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.page-card {
  padding: 24px;
}

.eyebrow {
  color: var(--accent);
  font-weight: 700;
}

.cash {
  margin: 12px 0 18px;
  font-size: 20px;
  font-weight: 700;
}

@media (max-width: 960px) {
  .trade-grid {
    grid-template-columns: 1fr;
  }
}
</style>
