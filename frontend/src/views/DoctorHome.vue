<template>
  <el-container style="height:100%">
    <el-aside width="220px" class="brand-gradient">
      <div class="logo">云医约 · 医师端</div>
      <el-menu :default-active="tab" background-color="transparent" text-color="#e6fffb" @select="tab=$event">
        <el-menu-item index="queue"><el-icon><User /></el-icon>接诊队列</el-menu-item>
        <el-menu-item index="visits"><el-icon><Document /></el-icon>就诊记录</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="topbar"><b>{{ user.realName }} 医师工作台</b>
        <el-button text @click="logout">退出</el-button>
      </el-header>
      <el-main>
        <el-card>
          <div class="toolbar">
            <el-date-picker v-model="date" type="date" value-format="YYYY-MM-DD" placeholder="出诊日期" @change="load" />
            <el-select v-model="status" clearable placeholder="全部状态" style="width:150px" @change="load">
              <el-option label="已预约" value="CREATED" />
              <el-option label="已签到" value="CHECKED_IN" />
              <el-option label="就诊中" value="IN_PROGRESS" />
              <el-option label="已完成" value="VISITED" />
              <el-option label="爽约" value="NO_SHOW" />
            </el-select>
            <el-button type="primary" @click="load">查询</el-button>
          </div>
          <el-table :data="list" stripe>
            <el-table-column prop="slot_no" label="号序" width="80" />
            <el-table-column prop="patient_name" label="患者" width="110" />
            <el-table-column label="性别" width="70">
              <template #default="{row}">{{ row.gender===1?'男':'女' }}</template>
            </el-table-column>
            <el-table-column prop="id_card_last4" label="证件后四位" width="110" />
            <el-table-column prop="work_date" label="日期" width="115" />
            <el-table-column label="时段" width="80">
              <template #default="{row}">{{ row.period===1?'上午':'下午' }}</template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{row}"><el-tag :type="type[row.status]">{{ map[row.status] }}</el-tag></template>
            </el-table-column>
            <el-table-column label="操作" width="300">
              <template #default="{row}">
                <el-button size="small" @click="act(row,'check-in')" v-if="row.status==='CREATED'">签到</el-button>
                <el-button size="small" type="primary" @click="act(row,'call')" v-if="['CHECKED_IN','CREATED'].includes(row.status)">叫号/开始</el-button>
                <el-button size="small" type="success" @click="openVisit(row)" v-if="['IN_PROGRESS','CHECKED_IN'].includes(row.status)">填写病历</el-button>
                <el-button size="small" type="danger" @click="markNoShow(row)" v-if="['CREATED','CHECKED_IN'].includes(row.status)">爽约</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-main>
    </el-container>

    <el-dialog v-model="visitDialog" title="就诊记录" width="640px">
      <el-form label-width="90px">
        <el-form-item label="诊断"><el-input v-model="visit.diagnosis" type="textarea" rows="2" /></el-form-item>
        <el-form-item label="医嘱"><el-input v-model="visit.advice" type="textarea" rows="3" /></el-form-item>
        <el-form-item label="处方"><el-input v-model="visit.prescription" type="textarea" rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visitDialog=false">取消</el-button>
        <el-button type="primary" @click="submitVisit">完成接诊</el-button>
      </template>
    </el-dialog>
  </el-container>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '../api'

const router = useRouter()
const user = JSON.parse(localStorage.getItem('yyy_user') || '{}')
const tab = ref('queue')
const date = ref(new Date().toISOString().slice(0,10))
const status = ref('')
const list = ref([])
const visitDialog = ref(false)
const visit = reactive({ appointmentNo:'', diagnosis:'', advice:'', prescription:'' })
const map = { CREATED:'已预约', CHECKED_IN:'已签到', IN_PROGRESS:'就诊中', VISITED:'已完成', CANCELLED:'已取消', NO_SHOW:'爽约' }
const type = { CREATED:'primary', CHECKED_IN:'warning', IN_PROGRESS:'success', VISITED:'success', CANCELLED:'info', NO_SHOW:'danger' }

async function load(){ list.value = await http.get('/doctor/appointments',{params:{date:date.value,status:status.value}}) }
async function act(row, event){
  await http.post(`/appointments/${row.appointment_no}/${event}`)
  ElMessage.success('操作成功'); load()
}
function openVisit(row){
  visit.appointmentNo=row.appointment_no; visit.diagnosis=''; visit.advice=''; visit.prescription=''
  visitDialog.value=true
}
async function submitVisit(){
  await http.post('/doctor/visits', visit)
  ElMessage.success('就诊记录已提交'); visitDialog.value=false; load()
}
async function markNoShow(row){
  await ElMessageBox.confirm('确认标记为爽约？累计3次将限制预约。','爽约处理',{type:'warning'})
  await http.post(`/appointments/${row.appointment_no}/no-show`)
  ElMessage.success('已标记爽约'); load()
}
function logout(){ localStorage.removeItem('yyy_user'); router.push('/login') }
onMounted(load)
</script>

<style scoped>
.logo{height:64px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:18px}
:deep(.el-menu){border-right:none}.topbar{background:#fff;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #e5e7eb}
</style>
