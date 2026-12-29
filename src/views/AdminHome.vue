<template>
  <el-container style="height:100%">
    <el-aside width="225px" class="brand-gradient">
      <div class="logo">云医约 · 管理端</div>
      <el-menu :default-active="tab" background-color="transparent" text-color="#e6fffb" @select="changeTab">
        <el-menu-item index="dashboard"><el-icon><DataAnalysis /></el-icon>运营看板</el-menu-item>
        <el-menu-item index="appointments"><el-icon><Tickets /></el-icon>预约管理</el-menu-item>
        <el-menu-item index="schedules"><el-icon><Calendar /></el-icon>排班号源</el-menu-item>
        <el-menu-item index="departments"><el-icon><OfficeBuilding /></el-icon>科室管理</el-menu-item>
        <el-menu-item index="users"><el-icon><UserFilled /></el-icon>用户与参数</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="topbar"><b>{{ user.realName }} 运营管理后台</b><el-button text @click="logout">退出</el-button></el-header>
      <el-main>
        <div v-show="tab==='dashboard'">
          <el-row :gutter="16">
            <el-col :span="6" v-for="c in cards" :key="c.label">
              <el-card class="stat-card"><div class="stat-value" :style="{color:c.color}">{{ c.value }}</div><div class="stat-label">{{ c.label }}</div></el-card>
            </el-col>
          </el-row>
          <el-row :gutter="16" style="margin-top:16px">
            <el-col :span="14"><el-card header="近7日预约趋势"><div ref="trendChart" class="chart-box"></div></el-card></el-col>
            <el-col :span="10"><el-card header="预约状态分布"><div ref="statusChart" class="chart-box"></div></el-card></el-col>
          </el-row>
          <el-card header="热门科室预约量" style="margin-top:16px"><div ref="deptChart" class="chart-box"></div></el-card>
        </div>

        <div v-show="tab==='appointments'">
          <el-card>
            <div class="toolbar">
              <el-input v-model="aptQuery.keyword" placeholder="单号/患者/医师" clearable style="width:210px" />
              <el-select v-model="aptQuery.status" placeholder="状态" clearable style="width:140px">
                <el-option v-for="(label,value) in statusMap" :key="value" :label="label" :value="value" />
              </el-select>
              <el-date-picker v-model="aptQuery.date" type="date" value-format="YYYY-MM-DD" placeholder="日期" />
              <el-button type="primary" @click="loadAppointments">查询</el-button>
            </div>
            <el-table :data="appointments" stripe height="620">
              <el-table-column prop="appointment_no" label="单号" width="185" />
              <el-table-column prop="patient_name" label="患者" width="100" />
              <el-table-column prop="doctor_name" label="医师" width="100" />
              <el-table-column prop="department_name" label="科室" width="120" />
              <el-table-column prop="work_date" label="日期" width="110" />
              <el-table-column label="时段" width="80"><template #default="{row}">{{ row.period===1?'上午':'下午' }}</template></el-table-column>
              <el-table-column label="状态" width="100"><template #default="{row}"><el-tag>{{ statusMap[row.status] }}</el-tag></template></el-table-column>
              <el-table-column prop="book_time" label="预约时间" min-width="160" />
            </el-table>
          </el-card>
        </div>

        <div v-show="tab==='schedules'">
          <el-card style="margin-bottom:16px">
            <div class="toolbar">
              <b>批量生成排班</b>
              <el-select v-model="scheduleForm.doctorId" placeholder="医师" style="width:180px">
                <el-option v-for="d in doctors" :key="d.id" :label="`${d.name} ${d.title}`" :value="d.id" />
              </el-select>
              <el-date-picker v-model="scheduleForm.startDate" type="date" value-format="YYYY-MM-DD" />
              <el-input-number v-model="scheduleForm.days" :min="1" :max="30" />
              <el-input-number v-model="scheduleForm.quota" :min="1" :max="100" />
              <el-checkbox-group v-model="scheduleForm.periods"><el-checkbox :value="1">上午</el-checkbox><el-checkbox :value="2">下午</el-checkbox></el-checkbox-group>
              <el-button type="primary" :loading="scheduleLoading" @click="generateSchedules">生成/补齐号源</el-button>
            </div>
          </el-card>
          <el-card>
            <div class="toolbar">
              <el-select v-model="scheduleQuery.departmentId" placeholder="科室" clearable style="width:170px">
                <el-option v-for="d in departments" :key="d.id" :label="d.name" :value="d.id" />
              </el-select>
              <el-button @click="loadSchedules">查询排班</el-button>
            </div>
            <el-table :data="schedules" stripe>
              <el-table-column prop="work_date" label="日期" width="115" />
              <el-table-column label="时段" width="80"><template #default="{row}">{{ row.period===1?'上午':'下午' }}</template></el-table-column>
              <el-table-column prop="department_name" label="科室" /><el-table-column prop="doctor_name" label="医师" />
              <el-table-column label="号源" width="130"><template #default="{row}">{{ row.remain }}/{{ row.quota_total }}</template></el-table-column>
              <el-table-column prop="status" label="状态" width="100" />
            </el-table>
          </el-card>
        </div>

        <div v-show="tab==='departments'">
          <el-card>
            <div class="toolbar"><b>科室列表</b><div class="spacer"></div><el-button type="primary" @click="editDept(null)">新增科室</el-button></div>
            <el-table :data="departments" stripe>
              <el-table-column prop="code" label="编码" width="120" /><el-table-column prop="name" label="名称" width="160" />
              <el-table-column prop="category" label="分类" width="140" /><el-table-column prop="location" label="位置" />
              <el-table-column label="操作" width="100"><template #default="{row}"><el-button size="small" @click="editDept(row)">编辑</el-button></template></el-table-column>
            </el-table>
          </el-card>
        </div>

        <div v-show="tab==='users'">
          <el-card style="margin-bottom:16px">
            <div class="toolbar">
              <b>用户管理</b>
              <div class="spacer"></div>
              <el-button type="primary" @click="openDoctorDialog">新增医师</el-button>
              <el-button @click="loadUsers">刷新</el-button>
            </div>
            <el-table :data="users" stripe max-height="330">
              <el-table-column prop="username" label="账号" /><el-table-column prop="real_name" label="姓名" />
              <el-table-column prop="phone" label="手机号" /><el-table-column label="角色" width="90">
                <template #default="{row}">{{ {1:'患者',2:'医师',3:'管理员'}[row.role] }}</template>
              </el-table-column>
              <el-table-column label="状态" width="100">
                <template #default="{row}">
                  <el-switch :model-value="row.status===1" @change="v=>toggleUser(row,v)" />
                </template>
              </el-table-column>
            </el-table>
          </el-card>
          <el-card>
            <div class="toolbar"><b>系统参数</b></div>
            <el-table :data="configs" stripe>
              <el-table-column prop="config_key" label="参数键" width="260" />
              <el-table-column prop="config_value" label="参数值" />
              <el-table-column prop="remark" label="说明" />
              <el-table-column label="操作" width="100"><template #default="{row}"><el-button size="small" @click="editConfig(row)">修改</el-button></template></el-table-column>
            </el-table>
          </el-card>
        </div>
      </el-main>
    </el-container>

    <el-dialog v-model="deptDialog" title="科室信息" width="500px">
      <el-form label-width="90px">
        <el-form-item label="编码"><el-input v-model="deptForm.code" /></el-form-item>
        <el-form-item label="名称"><el-input v-model="deptForm.name" /></el-form-item>
        <el-form-item label="分类"><el-input v-model="deptForm.category" /></el-form-item>
        <el-form-item label="位置"><el-input v-model="deptForm.location" /></el-form-item>
        <el-form-item label="简介"><el-input v-model="deptForm.intro" type="textarea" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="deptDialog=false">取消</el-button><el-button type="primary" @click="saveDept">保存</el-button></template>
    </el-dialog>

    <el-dialog v-model="doctorDialog" title="新增医师" width="520px">
      <el-form label-width="92px">
        <el-form-item label="登录账号" required>
          <el-input v-model="doctorForm.username" placeholder="至少3位，用于登录医师端" />
        </el-form-item>
        <el-form-item label="初始密码">
          <el-input v-model="doctorForm.password" placeholder="至少6位，默认 123456" />
        </el-form-item>
        <el-form-item label="医师姓名" required><el-input v-model="doctorForm.name" /></el-form-item>
        <el-form-item label="性别">
          <el-radio-group v-model="doctorForm.gender">
            <el-radio :value="1">男</el-radio>
            <el-radio :value="2">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="手机号"><el-input v-model="doctorForm.phone" placeholder="选填" /></el-form-item>
        <el-form-item label="医师工号" required><el-input v-model="doctorForm.doctorNo" placeholder="如 D2026001" /></el-form-item>
        <el-form-item label="所属科室" required>
          <el-select v-model="doctorForm.departmentId" placeholder="选择科室" style="width:100%">
            <el-option v-for="d in departments" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="职称" required>
          <el-select v-model="doctorForm.title" placeholder="选择职称" style="width:100%">
            <el-option v-for="t in doctorTitles" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>
        <el-form-item label="擅长方向">
          <el-input v-model="doctorForm.specialty" type="textarea" rows="2" placeholder="选填，如呼吸系统疾病诊治" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="doctorDialog=false">取消</el-button>
        <el-button type="primary" :loading="doctorSaving" @click="saveDoctor">创建医师账号</el-button>
      </template>
    </el-dialog>
  </el-container>
</template>

<script setup>
import { ref, reactive, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '../api'

const router = useRouter()
const user = JSON.parse(localStorage.getItem('yyy_user') || '{}')
const tab = ref('dashboard')
const statusMap = { CREATED:'已预约', CHECKED_IN:'已签到', IN_PROGRESS:'就诊中', VISITED:'已完成', CANCELLED:'已取消', NO_SHOW:'爽约' }
const overview = ref({ summary:{} })
const cards = ref([])
const appointments=ref([]), departments=ref([]), doctors=ref([]), schedules=ref([]), users=ref([]), configs=ref([])
const aptQuery=reactive({keyword:'',status:'',date:''})
const scheduleQuery=reactive({departmentId:null})
const scheduleForm=reactive({doctorId:null,startDate:new Date().toISOString().slice(0,10),days:7,quota:20,periods:[1,2]})
const scheduleLoading=ref(false)
const deptDialog=ref(false)
const deptForm=reactive({id:null,code:'',name:'',category:'',location:'',intro:''})
const doctorDialog=ref(false)
const doctorSaving=ref(false)
const doctorTitles=['主任医师','副主任医师','主治医师','住院医师']
const emptyDoctorForm=()=>({username:'',password:'123456',name:'',gender:1,phone:'',doctorNo:'',departmentId:null,title:'',specialty:''})
const doctorForm=reactive(emptyDoctorForm())
const trendChart=ref(),statusChart=ref(),deptChart=ref()
let charts=[]

async function loadOverview(){
  overview.value=await http.get('/stats/overview')
  const s=overview.value.summary
  cards.value=[
    {label:'患者总数',value:s.patientCount,color:'#0ea5e9'},
    {label:'医师总数',value:s.doctorCount,color:'#0f766e'},
    {label:'预约总量',value:s.appointmentCount,color:'#7c3aed'},
    {label:'已完成',value:s.visitedCount,color:'#16a34a'}
  ]
  await nextTick(); renderCharts()
}
function renderCharts(){
  charts.forEach(c=>c.dispose()); charts=[]
  const o=overview.value
  const t=echarts.init(trendChart.value); t.setOption({tooltip:{trigger:'axis'},legend:{data:['预约','完成','异常']},xAxis:{type:'category',data:o.trend?.map(x=>x.date)||[]},yAxis:{type:'value'},series:[
    {name:'预约',type:'line',smooth:true,data:o.trend?.map(x=>x.total)||[],areaStyle:{}},
    {name:'完成',type:'line',smooth:true,data:o.trend?.map(x=>x.visited)||[]},
    {name:'异常',type:'bar',data:o.trend?.map(x=>x.abnormal)||[]}
  ]}); charts.push(t)
  const st=echarts.init(statusChart.value); st.setOption({tooltip:{},series:[{type:'pie',radius:['42%','70%'],data:(o.status||[]).map(x=>({name:statusMap[x.name]||x.name,value:x.value}))}]}); charts.push(st)
  const dp=echarts.init(deptChart.value); dp.setOption({tooltip:{},xAxis:{type:'category',data:(o.departments||[]).map(x=>x.name)},yAxis:{type:'value'},series:[{type:'bar',data:(o.departments||[]).map(x=>x.value),itemStyle:{color:'#0ea5e9',borderRadius:[6,6,0,0]}}]}); charts.push(dp)
}
async function loadAppointments(){ appointments.value=await http.get('/admin/appointments',{params:aptQuery}) }
async function loadBase(){ departments.value=await http.get('/departments'); doctors.value=await http.get('/doctors') }
async function loadSchedules(){ schedules.value=await http.get('/schedules',{params:{departmentId:scheduleQuery.departmentId}}) }
async function generateSchedules(){
  if(!scheduleForm.doctorId) return ElMessage.warning('请先选择医师')
  scheduleLoading.value=true
  try{
    await http.post('/admin/schedules/generate',scheduleForm)
    ElMessage.success('排班与号源已生成/补齐')
    loadSchedules()
  }finally{ scheduleLoading.value=false }
}
function editDept(row){ Object.assign(deptForm,row||{id:null,code:'',name:'',category:'',location:'',intro:''}); deptDialog.value=true }
async function saveDept(){ await http.post('/admin/departments',deptForm); ElMessage.success('保存成功'); deptDialog.value=false; loadBase() }
function openDoctorDialog(){ Object.assign(doctorForm,emptyDoctorForm()); doctorDialog.value=true }
async function saveDoctor(){
  if(!doctorForm.username || doctorForm.username.trim().length<3) return ElMessage.warning('登录账号至少3位')
  if(!doctorForm.password || doctorForm.password.length<6) return ElMessage.warning('初始密码至少6位')
  if(!doctorForm.name || !doctorForm.name.trim()) return ElMessage.warning('请填写医师姓名')
  if(!doctorForm.doctorNo || !doctorForm.doctorNo.trim()) return ElMessage.warning('请填写医师工号')
  if(!doctorForm.departmentId) return ElMessage.warning('请选择所属科室')
  if(!doctorForm.title) return ElMessage.warning('请选择职称')
  doctorSaving.value=true
  try{
    await http.post('/admin/doctors',doctorForm)
    ElMessage.success(`医师创建成功，可用 ${doctorForm.username} / ${doctorForm.password} 登录医师端`)
    doctorDialog.value=false
    await Promise.all([loadUsers(),loadBase()])
  }finally{ doctorSaving.value=false }
}
async function loadUsers(){ users.value=await http.get('/admin/users'); configs.value=await http.get('/admin/config') }
async function toggleUser(row,v){ await http.put(`/admin/users/${row.id}/status`,{status:v?1:0}); ElMessage.success('已更新') }
async function editConfig(row){ const {value}=await ElMessageBox.prompt('参数值',row.config_key,{inputValue:row.config_value}); await http.put(`/admin/config/${row.config_key}`,{value}); loadUsers() }
async function changeTab(t){ tab.value=t; await nextTick(); if(t==='appointments') loadAppointments(); if(t==='schedules'){await loadBase();loadSchedules()} if(t==='departments') loadBase(); if(t==='users') loadUsers(); if(t==='dashboard') loadOverview() }
function logout(){ localStorage.removeItem('yyy_user'); router.push('/login') }
onMounted(async()=>{ await loadBase(); loadOverview(); window.addEventListener('resize',()=>charts.forEach(c=>c.resize())) })
</script>

<style scoped>
.logo{height:64px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:18px}
:deep(.el-menu){border-right:none}.topbar{background:#fff;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #e5e7eb}
</style>
