<template>
  <el-container style="height:100%">
    <el-aside width="230px" class="brand-gradient">
      <div class="logo">云医约 · 患者端</div>
      <el-menu :default-active="tab" background-color="transparent" text-color="#e6fffb" active-text-color="#ffffff" @select="tab=$event">
        <el-menu-item index="book"><el-icon><Calendar /></el-icon><span>预约挂号</span></el-menu-item>
        <el-menu-item index="mine"><el-icon><Tickets /></el-icon><span>我的预约</span></el-menu-item>
        <el-menu-item index="patients"><el-icon><UserFilled /></el-icon><span>就诊人</span></el-menu-item>
        <el-menu-item index="messages"><el-icon><Bell /></el-icon><span>消息通知</span></el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="topbar">
        <b>你好，{{ user.realName }}</b>
        <div>
          <el-badge :value="unread" class="bell">
            <el-button text @click="switchTab('messages')"><el-icon size="18"><Bell /></el-icon></el-button>
          </el-badge>
          <el-button text @click="logout">退出登录</el-button>
        </div>
      </el-header>
      <el-main>
        <!-- 预约挂号 -->
        <div v-show="tab==='book'">
          <el-card class="page-card">
            <div class="toolbar">
              <el-select v-model="query.departmentId" placeholder="选择科室" clearable style="width:180px" @change="loadDoctors">
                <el-option v-for="d in departments" :key="d.id" :label="d.name" :value="d.id" />
              </el-select>
              <el-select v-model="query.doctorId" placeholder="选择医师" clearable style="width:180px">
                <el-option v-for="d in doctors" :key="d.id" :label="`${d.name} · ${d.title}`" :value="d.id" />
              </el-select>
              <el-date-picker v-model="dateRange" type="daterange" value-format="YYYY-MM-DD"
                start-placeholder="开始日期" end-placeholder="结束日期" />
              <el-button type="primary" @click="loadSchedules">查询排班</el-button>
            </div>
            <el-table :data="schedules" stripe>
              <el-table-column prop="work_date" label="日期" width="120" />
              <el-table-column label="时段" width="90">
                <template #default="{row}">{{ row.period===1?'上午':'下午' }}</template>
              </el-table-column>
              <el-table-column prop="department_name" label="科室" width="140" />
              <el-table-column label="医师" width="150">
                <template #default="{row}">{{ row.doctor_name }}（{{ row.title }}）</template>
              </el-table-column>
              <el-table-column label="剩余号源" width="120">
                <template #default="{row}">
                  <el-tag :type="row.remain>0?'success':'info'">{{ row.remain }} / {{ row.quota_total }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作">
                <template #default="{row}">
                  <el-button type="primary" size="small" :disabled="row.remain<=0" @click="openSlots(row)">选择号源</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>

        <!-- 我的预约 -->
        <div v-show="tab==='mine'">
          <el-card>
            <div class="toolbar">
              <el-select v-model="mineStatus" placeholder="全部状态" clearable style="width:160px" @change="loadMine">
                <el-option v-for="(label,value) in statusMap" :key="value" :label="label" :value="value" />
              </el-select>
              <el-button @click="loadMine">刷新</el-button>
            </div>
            <el-table :data="appointments" stripe>
              <el-table-column prop="appointment_no" label="预约单号" width="190" />
              <el-table-column prop="work_date" label="就诊日期" width="115" />
              <el-table-column label="时段/号序" width="110">
                <template #default="{row}">{{ row.period===1?'上午':'下午' }} {{ row.slot_no }}号</template>
              </el-table-column>
              <el-table-column prop="department_name" label="科室" width="130" />
              <el-table-column prop="doctor_name" label="医师" width="110" />
              <el-table-column label="状态" width="110">
                <template #default="{row}"><el-tag :type="statusType[row.status]">{{ statusMap[row.status] }}</el-tag></template>
              </el-table-column>
              <el-table-column label="操作" width="260">
                <template #default="{row}">
                  <el-button v-if="row.status==='CREATED'" size="small" @click="checkIn(row)">签到</el-button>
                  <el-button v-if="row.status==='CREATED'" size="small" @click="openReschedule(row)">改约</el-button>
                  <el-popconfirm title="确认取消该预约？号源将释放" @confirm="cancel(row)">
                    <template #reference><el-button v-if="row.status==='CREATED'" size="small" type="danger">取消</el-button></template>
                  </el-popconfirm>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>

        <!-- 就诊人 -->
        <div v-show="tab==='patients'">
          <el-card>
            <div class="toolbar"><b>常用就诊人</b><div class="spacer"></div>
              <el-button type="primary" @click="patientDialog=true">新增就诊人</el-button>
            </div>
            <el-table :data="patients" stripe>
              <el-table-column prop="name" label="姓名" />
              <el-table-column label="性别"><template #default="{row}">{{ row.gender===1?'男':'女' }}</template></el-table-column>
              <el-table-column prop="phone" label="手机号" />
              <el-table-column prop="relation" label="关系" />
              <el-table-column label="爽约次数" width="110">
                <template #default="{row}"><el-tag :type="row.no_show_count>=3?'danger':'warning'">{{ row.no_show_count }}</el-tag></template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>

        <!-- 消息 -->
        <div v-show="tab==='messages'">
          <el-card>
            <div class="toolbar"><b>通知消息</b><div class="spacer"></div><el-button @click="readAll">全部已读</el-button></div>
            <el-timeline>
              <el-timeline-item v-for="n in notifications" :key="n.id" :timestamp="n.create_time"
                :type="n.read_flag?'info':'primary'">
                <b>{{ n.title }}</b>
                <div :style="{color:n.read_flag?'#94a3b8':'#334155'}">{{ n.content }}</div>
              </el-timeline-item>
            </el-timeline>
          </el-card>
        </div>
      </el-main>
    </el-container>

    <!-- 号源选择/改约 -->
    <el-dialog v-model="slotDialog" :title="rescheduleNo?'选择改约号源':'确认预约号源'" width="820px">
      <div class="toolbar">
        <el-date-picker v-model="pickDate" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" @change="loadPickSchedules" />
        <el-select v-model="pickDepartment" placeholder="科室" style="width:160px" @change="loadPickSchedules">
          <el-option v-for="d in departments" :key="d.id" :label="d.name" :value="d.id" />
        </el-select>
      </div>
      <el-table :data="pickSchedules" max-height="240" highlight-current-row @current-change="onPickSchedule">
        <el-table-column prop="work_date" label="日期" width="110" />
        <el-table-column label="时段" width="80"><template #default="{row}">{{ row.period===1?'上午':'下午' }}</template></el-table-column>
        <el-table-column prop="doctor_name" label="医师" />
        <el-table-column label="剩余" width="90"><template #default="{row}">{{ row.remain }}</template></el-table-column>
      </el-table>
      <div v-if="pickSlots.length" style="margin-top:14px">
        <b>号序：</b>
        <el-radio-group v-model="selectedSlot">
          <el-radio-button v-for="s in pickSlots" :key="s.id" :value="s.id" :disabled="s.remain<=0">
            {{ s.slot_no }}号{{ s.remain>0?`(余${s.remain})`:'(满)' }}
          </el-radio-button>
        </el-radio-group>
      </div>
      <el-input v-if="!rescheduleNo" v-model="condition" type="textarea" rows="3" placeholder="病情简述（加密存储，可选）" style="margin-top:14px" />
      <template #footer>
        <el-button @click="slotDialog=false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="confirmSlot">确认</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="patientDialog" title="新增就诊人" width="420px">
      <el-form label-width="90px">
        <el-form-item label="姓名"><el-input v-model="newPatient.name" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="newPatient.phone" /></el-form-item>
        <el-form-item label="关系"><el-input v-model="newPatient.relation" placeholder="如：父亲/母亲" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="patientDialog=false">取消</el-button>
        <el-button type="primary" @click="addPatient">保存</el-button></template>
    </el-dialog>
  </el-container>
</template>

<script setup>
import { reactive, ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '../api'

const router = useRouter()
const user = JSON.parse(localStorage.getItem('yyy_user') || '{}')
const tab = ref('book')
const departments = ref([]), doctors = ref([]), schedules = ref([])
const appointments = ref([]), patients = ref([]), notifications = ref([])
const dateRange = ref([])
const query = reactive({ departmentId: null, doctorId: null })
const mineStatus = ref('')
const statusMap = { CREATED:'已预约', CHECKED_IN:'已签到', IN_PROGRESS:'就诊中', VISITED:'已完成', CANCELLED:'已取消', NO_SHOW:'爽约' }
const statusType = { CREATED:'primary', CHECKED_IN:'warning', IN_PROGRESS:'success', VISITED:'success', CANCELLED:'info', NO_SHOW:'danger' }
const unread = computed(() => notifications.value.filter(n=>!n.read_flag).length)

const slotDialog = ref(false), pickSchedules = ref([]), pickSlots = ref([]), selectedSlot = ref(null)
const pickDate = ref(''), pickDepartment = ref(null), condition = ref(''), submitting = ref(false)
const rescheduleNo = ref('')
const patientDialog = ref(false)
const newPatient = reactive({ name:'', phone:'', relation:'家属' })

function switchTab(t) { tab.value=t; if(t==='mine') loadMine(); if(t==='patients') loadPatients(); if(t==='messages') loadNotifications() }
function logout(){ localStorage.removeItem('yyy_user'); router.push('/login') }

async function loadDepartments(){ departments.value = await http.get('/departments') }
async function loadDoctors(){ doctors.value = query.departmentId ? await http.get('/doctors',{params:{departmentId:query.departmentId}}) : [] }
async function loadSchedules(){
  const params = { departmentId:query.departmentId, doctorId:query.doctorId }
  if(dateRange.value?.length===2){ params.startDate=dateRange.value[0]; params.endDate=dateRange.value[1] }
  schedules.value = await http.get('/schedules',{params})
}
async function loadMine(){ appointments.value = await http.get('/appointments/mine',{params:{status:mineStatus.value}}) }
async function loadPatients(){ patients.value = await http.get('/patients') }
async function loadNotifications(){ notifications.value = await http.get('/notifications') }

async function openSlots(row){
  rescheduleNo.value=''; condition.value=''; selectedSlot.value=null; pickSlots.value=[]
  pickDepartment.value=row.department_id; pickDate.value=row.work_date
  pickSchedules.value=[row]
  await onPickSchedule(row)
  slotDialog.value=true
}
async function openReschedule(row){
  rescheduleNo.value=row.appointment_no; selectedSlot.value=null; pickSlots.value=[]
  pickDepartment.value=row.department_id
  pickDate.value=''
  await loadPickSchedules()
  slotDialog.value=true
}
async function loadPickSchedules(){
  const params={departmentId:pickDepartment.value}
  if(pickDate.value){ params.startDate=pickDate.value; params.endDate=pickDate.value }
  pickSchedules.value = await http.get('/schedules',{params})
}
async function onPickSchedule(row){
  if(!row) return
  selectedSlot.value=null
  pickSlots.value = await http.get(`/schedules/${row.id}/slots`)
}
async function confirmSlot(){
  if(!selectedSlot.value) return ElMessage.warning('请选择号序')
  submitting.value=true
  try{
    if(rescheduleNo.value){
      await http.put(`/appointments/${rescheduleNo.value}/reschedule`,{newSlotId:selectedSlot.value})
      ElMessage.success('改约成功'); await loadMine()
    }else{
      const data = await http.post('/appointments',{slotId:selectedSlot.value,condition:condition.value})
      ElMessage.success(`预约成功：${data.appointmentNo}`); await loadSchedules(); await loadMine()
    }
    slotDialog.value=false
  }finally{ submitting.value=false }
}
async function cancel(row){
  const { value } = await ElMessageBox.prompt('取消原因（可选）','取消预约',{confirmButtonText:'确认取消',cancelButtonText:'返回',inputValue:'患者取消'})
  await http.put(`/appointments/${row.appointment_no}/cancel`,{reason:value})
  ElMessage.success('已取消'); loadMine(); loadSchedules()
}
async function checkIn(row){ await http.post(`/appointments/${row.appointment_no}/check-in`); ElMessage.success('签到成功'); loadMine() }
async function addPatient(){
  await http.post('/patients',newPatient); ElMessage.success('已添加'); patientDialog.value=false; loadPatients()
}
async function readAll(){ await http.put('/notifications/read-all'); loadNotifications() }

onMounted(async()=>{
  await loadDepartments(); await loadSchedules(); await loadMine(); loadNotifications()
})
</script>

<style scoped>
.logo { height:64px; display:flex; align-items:center; justify-content:center; font-size:19px; font-weight:700; letter-spacing:1px; }
:deep(.el-menu){ border-right:none; }
.topbar { background:#fff; display:flex; align-items:center; justify-content:space-between; border-bottom:1px solid #e5e7eb; }
.bell { margin-right:12px; }
</style>
