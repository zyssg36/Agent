<template>
  <AppShell>
    <section class="hero glass-panel">
      <div>
        <div class="eyebrow">Multi-Agent Securities Workflow</div>
        <h2>问题识别 -> 混合检索 -> 研究对抗 -> 风控裁决 -> Loop 校验</h2>
        <p>在原有基本面、技术面、舆情面和风险面基础上，新增研究员辩论、模型路由和执行计划，让输出更接近真实投研协作流程。</p>
      </div>
      <el-tag type="success">Debate Enabled</el-tag>
    </section>

    <section class="workspace">
      <div class="glass-panel card">
        <h3>批量分析</h3>
        <el-form label-position="top">
          <el-form-item label="股票代码">
            <el-input v-model="symbolsInput" placeholder="如 600519.SH, 000001.SZ, 300750.SZ" />
          </el-form-item>
          <el-form-item label="复杂证券问题">
            <el-input
              v-model="question"
              type="textarea"
              :rows="5"
              placeholder="例如：请从基本面、交易结构、舆情和风险约束角度，分析这些股票未来一个季度的配置价值。"
            />
          </el-form-item>
          <el-form-item>
            <el-switch v-model="useExternalSearch" active-text="启用外部实时搜索" />
          </el-form-item>
          <el-button type="primary" :loading="loading" @click="runAnalysis">开始分析</el-button>
        </el-form>
      </div>

      <div class="glass-panel card">
        <h3>实时进度</h3>
        <el-timeline>
          <el-timeline-item v-for="item in events" :key="item.id" :timestamp="item.time">
            {{ item.message }}
          </el-timeline-item>
        </el-timeline>
      </div>
    </section>

    <section v-if="report" class="grid-block">
      <div class="glass-panel card">
        <div class="result-top">
          <div>
            <div class="eyebrow">统一结构化证券问答结果</div>
            <h3>{{ report.request_id }}</h3>
          </div>
          <el-button @click="exportReport">导出 Markdown</el-button>
        </div>
        <p class="summary">{{ report.summary }}</p>
        <div class="meta-grid">
          <div class="meta-item">
            <span class="meta-label">意图</span>
            <strong>{{ report.question_profile.intent }}</strong>
          </div>
          <div class="meta-item">
            <span class="meta-label">周期</span>
            <strong>{{ report.question_profile.horizon }}</strong>
          </div>
          <div class="meta-item">
            <span class="meta-label">风格</span>
            <strong>{{ report.question_profile.style }}</strong>
          </div>
          <div class="meta-item">
            <span class="meta-label">推荐</span>
            <strong>{{ report.recommendation }}</strong>
          </div>
        </div>
      </div>

      <div class="glass-panel card">
        <h3>模型能力路由</h3>
        <el-table :data="report.model_routes">
          <el-table-column prop="role" label="角色" />
          <el-table-column prop="provider" label="供应商" />
          <el-table-column prop="model" label="模型" />
          <el-table-column prop="reasoning_depth" label="深度" />
          <el-table-column prop="rationale" label="原因" show-overflow-tooltip />
        </el-table>
      </div>

      <div v-for="item in report.symbol_analyses" :key="item.symbol" class="glass-panel card">
        <div class="symbol-head">
          <div>
            <div class="eyebrow">{{ item.symbol }}</div>
            <h3>{{ item.recommendation }}</h3>
          </div>
          <div class="quality-box">
            <div>置信度 {{ item.confidence }}</div>
            <div>数据质量 {{ item.data_quality }}</div>
          </div>
        </div>
        <p class="summary">{{ item.summary }}</p>

        <el-row :gutter="16">
          <el-col :span="12">
            <h4>研究对抗</h4>
            <el-timeline>
              <el-timeline-item v-for="round in item.debate_rounds" :key="round.round_id" :timestamp="`第 ${round.round_id} 轮`">
                {{ round.moderator_note }}
              </el-timeline-item>
            </el-timeline>
          </el-col>
          <el-col :span="12">
            <h4>Loop 检查</h4>
            <el-table :data="item.loop_checks">
              <el-table-column prop="iteration" label="轮次" />
              <el-table-column prop="focus" label="检查点" />
              <el-table-column prop="action" label="动作" />
            </el-table>
          </el-col>
        </el-row>

        <h4>执行计划</h4>
        <div class="plan-box">
          <div><strong>动作：</strong>{{ item.execution_plan.action }}</div>
          <div><strong>目标仓位：</strong>{{ item.execution_plan.target_position }}</div>
          <div><strong>入场规则：</strong>{{ item.execution_plan.entry_rules.join("；") }}</div>
          <div><strong>退出规则：</strong>{{ item.execution_plan.exit_rules.join("；") }}</div>
        </div>

        <el-row :gutter="16">
          <el-col :span="12">
            <h4>Agent 输出</h4>
            <el-table :data="item.agent_outputs">
              <el-table-column prop="agent" label="Agent" />
              <el-table-column prop="confidence" label="置信度" />
              <el-table-column prop="conclusion" label="结论" show-overflow-tooltip />
            </el-table>
          </el-col>
          <el-col :span="12">
            <h4>检索切片</h4>
            <el-table :data="item.retrievals">
              <el-table-column prop="source" label="来源" />
              <el-table-column prop="score" label="质量" />
              <el-table-column prop="summary" label="摘要" show-overflow-tooltip />
            </el-table>
          </el-col>
        </el-row>
      </div>
    </section>
  </AppShell>
</template>

<script setup>
import { onMounted, onUnmounted, ref } from "vue";
import { ElMessage } from "element-plus";
import client from "../api/client";
import AppShell from "../components/AppShell.vue";

const symbolsInput = ref("600519.SH, 000001.SZ");
const question = ref("请从基本面、交易结构、舆情和风险约束角度，分析这些股票未来一个季度的配置价值，并给出仓位建议。");
const useExternalSearch = ref(true);
const loading = ref(false);
const report = ref(null);
const events = ref([]);
let source;

function pushEvent(message) {
  events.value.unshift({
    id: `${Date.now()}-${Math.random()}`,
    time: new Date().toLocaleTimeString(),
    message
  });
}

async function runAnalysis() {
  loading.value = true;
  try {
    const symbols = symbolsInput.value.split(",").map((item) => item.trim()).filter(Boolean);
    const { data } = await client.post("/analysis/run", {
      symbols,
      question: question.value,
      use_external_search: useExternalSearch.value
    });
    report.value = data;
    pushEvent("批量分析已完成");
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || "分析失败");
  } finally {
    loading.value = false;
  }
}

async function exportReport() {
  if (!report.value) {
    return;
  }
  const { data } = await client.get(`/reports/${report.value.request_id}`);
  ElMessage.success(`Markdown 已导出到 ${data.formats.markdown}`);
}

onMounted(() => {
  source = new EventSource("http://localhost:8000/api/v1/system/sse/analysis");
  source.onmessage = (event) => {
    const data = JSON.parse(event.data);
    pushEvent(data.message || "收到系统消息");
  };
});

onUnmounted(() => {
  if (source) {
    source.close();
  }
});
</script>

<style scoped>
.hero,
.card {
  padding: 24px;
}

.workspace,
.grid-block {
  display: grid;
  gap: 20px;
}

.workspace {
  grid-template-columns: 1.15fr 0.85fr;
}

.eyebrow {
  color: var(--brand);
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.summary {
  color: var(--muted);
  line-height: 1.8;
}

.result-top,
.symbol-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.meta-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-top: 18px;
}

.meta-item,
.plan-box,
.quality-box {
  padding: 16px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.65);
}

.meta-label {
  display: block;
  color: var(--muted);
  margin-bottom: 6px;
}

.quality-box {
  text-align: right;
}

@media (max-width: 960px) {
  .workspace,
  .meta-grid {
    grid-template-columns: 1fr;
  }
}
</style>
