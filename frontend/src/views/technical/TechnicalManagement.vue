<template>
  <div class="view-stack">
    <section class="panel">
      <div class="toolbar">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="技术项目" name="items" />
          <el-tab-pane label="训练等级" name="levels" />
          <el-tab-pane label="球员等级" name="assignments" />
          <el-tab-pane label="技术统计" name="stats" />
        </el-tabs>
        <el-button type="primary" :icon="Plus" @click="openDialog()">新增</el-button>
      </div>
    </section>

    <section class="panel" v-if="activeTab === 'items'">
      <el-table :data="items" border>
        <el-table-column prop="name" label="项目" />
        <el-table-column prop="category" label="分类" width="120" />
        <el-table-column prop="description" label="说明" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column label="操作" width="120"><template #default="{ row }"><el-button :icon="Edit" size="small" @click="openDialog(row)" /></template></el-table-column>
      </el-table>
    </section>

    <section class="panel" v-if="activeTab === 'levels'">
      <el-table :data="levels" border>
        <el-table-column prop="item_id" label="项目ID" width="100" />
        <el-table-column prop="level" label="等级" width="90" />
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="target" label="达标目标" />
        <el-table-column label="操作" width="120"><template #default="{ row }"><el-button :icon="Edit" size="small" @click="openDialog(row)" /></template></el-table-column>
      </el-table>
    </section>

    <section class="panel" v-if="activeTab === 'assignments'">
      <el-table :data="assignments" border>
        <el-table-column prop="player_id" label="球员ID" width="100" />
        <el-table-column prop="item_id" label="项目ID" width="100" />
        <el-table-column prop="level_id" label="等级ID" width="100" />
        <el-table-column prop="assigned_date" label="分配日期" width="130" />
        <el-table-column prop="remark" label="备注" />
      </el-table>
    </section>

    <section class="panel" v-if="activeTab === 'stats'">
      <el-table :data="stats" border>
        <el-table-column prop="stat_date" label="日期" width="120" />
        <el-table-column prop="player_id" label="球员ID" width="90" />
        <el-table-column prop="shooting_rate" label="投篮%" width="100" />
        <el-table-column prop="three_point_rate" label="三分%" width="100" />
        <el-table-column prop="pass_success_rate" label="传球%" width="100" />
        <el-table-column prop="technical_score" label="综合分" width="100" />
        <el-table-column prop="turnovers" label="失误" width="80" />
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" title="技术数据维护" width="640px">
      <el-form label-position="top">
        <div class="form-grid" v-if="activeTab === 'items'">
          <el-form-item label="项目名称"><el-input v-model="form.name" /></el-form-item>
          <el-form-item label="分类"><el-input v-model="form.category" /></el-form-item>
          <el-form-item label="状态"><el-select v-model="form.status"><el-option label="启用" value="启用" /><el-option label="停用" value="停用" /></el-select></el-form-item>
          <el-form-item label="说明"><el-input v-model="form.description" /></el-form-item>
        </div>
        <div class="form-grid" v-if="activeTab === 'levels'">
          <el-form-item label="技术项目"><el-select v-model="form.item_id"><el-option v-for="item in items" :key="item.id" :label="item.name" :value="item.id" /></el-select></el-form-item>
          <el-form-item label="等级"><el-input-number v-model="form.level" :min="1" :max="5" /></el-form-item>
          <el-form-item label="等级名称"><el-input v-model="form.name" /></el-form-item>
          <el-form-item label="达标目标"><el-input v-model="form.target" /></el-form-item>
        </div>
        <div class="form-grid" v-if="activeTab === 'assignments'">
          <el-form-item label="球员"><el-select v-model="form.player_id"><el-option v-for="player in players" :key="player.id" :label="player.name" :value="player.id" /></el-select></el-form-item>
          <el-form-item label="项目"><el-select v-model="form.item_id"><el-option v-for="item in items" :key="item.id" :label="item.name" :value="item.id" /></el-select></el-form-item>
          <el-form-item label="等级"><el-select v-model="form.level_id"><el-option v-for="level in levels" :key="level.id" :label="`${level.item_id}-${level.name}`" :value="level.id" /></el-select></el-form-item>
          <el-form-item label="备注"><el-input v-model="form.remark" /></el-form-item>
        </div>
        <div class="form-grid" v-if="activeTab === 'stats'">
          <el-form-item label="球员"><el-select v-model="form.player_id"><el-option v-for="player in players" :key="player.id" :label="player.name" :value="player.id" /></el-select></el-form-item>
          <el-form-item label="日期"><el-date-picker v-model="form.stat_date" value-format="YYYY-MM-DD" type="date" /></el-form-item>
          <el-form-item label="投中/出手"><el-input v-model="shotText" placeholder="例如 42/60" /></el-form-item>
          <el-form-item label="三分/出手"><el-input v-model="threeText" placeholder="例如 14/25" /></el-form-item>
          <el-form-item label="传球成功/总数"><el-input v-model="passText" placeholder="例如 46/51" /></el-form-item>
          <el-form-item label="篮板"><el-input-number v-model="form.rebounds" :min="0" /></el-form-item>
          <el-form-item label="抢断"><el-input-number v-model="form.steals" :min="0" /></el-form-item>
          <el-form-item label="封盖"><el-input-number v-model="form.blocks" :min="0" /></el-form-item>
          <el-form-item label="失误"><el-input-number v-model="form.turnovers" :min="0" /></el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { Edit, Plus } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import { computed, onMounted, reactive, ref } from "vue";

import { api } from "../../api/modules";

const activeTab = ref("items");
const dialogVisible = ref(false);
const items = ref([]);
const levels = ref([]);
const assignments = ref([]);
const stats = ref([]);
const players = ref([]);
const form = reactive({});
const shotText = ref("");
const threeText = ref("");
const passText = ref("");

async function loadAll() {
  const [itemRes, levelRes, assignRes, statRes, playerRes] = await Promise.all([
    api.get("/technical-items"),
    api.get("/technical-levels"),
    api.get("/player-technical-levels"),
    api.get("/technical-stats"),
    api.get("/players")
  ]);
  items.value = itemRes.data.items;
  levels.value = levelRes.data.items;
  assignments.value = assignRes.data.items;
  stats.value = statRes.data.items;
  players.value = playerRes.data.items;
}

function openDialog(row) {
  Object.keys(form).forEach((key) => delete form[key]);
  shotText.value = "";
  threeText.value = "";
  passText.value = "";
  const defaults = {
    items: { name: "", category: "投篮", status: "启用", description: "" },
    levels: { item_id: items.value[0]?.id, level: 1, name: "1级", target: "" },
    assignments: { player_id: players.value[0]?.id, item_id: items.value[0]?.id, level_id: levels.value[0]?.id, remark: "" },
    stats: { player_id: players.value[0]?.id, stat_date: "", rebounds: 0, steals: 0, blocks: 0, turnovers: 0 }
  };
  Object.assign(form, row || defaults[activeTab.value]);
  if (row && activeTab.value === "stats") {
    shotText.value = `${row.shots_made}/${row.shots_attempted}`;
    threeText.value = `${row.threes_made}/${row.threes_attempted}`;
    passText.value = `${row.passes_success}/${row.passes_total}`;
  }
  dialogVisible.value = true;
}

function splitPair(text) {
  const [made, total] = String(text || "0/0").split("/").map((item) => Number(item || 0));
  return [made, total];
}

async function save() {
  const baseMap = {
    items: "/technical-items",
    levels: "/technical-levels",
    assignments: "/player-technical-levels",
    stats: "/technical-stats"
  };
  if (activeTab.value === "stats") {
    [form.shots_made, form.shots_attempted] = splitPair(shotText.value);
    [form.threes_made, form.threes_attempted] = splitPair(threeText.value);
    [form.passes_success, form.passes_total] = splitPair(passText.value);
  }
  const base = baseMap[activeTab.value];
  if (form.id && activeTab.value !== "assignments") await api.put(`${base}/${form.id}`, form);
  else await api.post(base, form);
  ElMessage.success("已保存");
  dialogVisible.value = false;
  await loadAll();
}

onMounted(loadAll);
</script>
