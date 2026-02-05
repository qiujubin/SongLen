<template>
  <div class="home">
    <div class="header">
      <div class="title-section">
        <h2 class="page-title">{{ currentPlaylistName }}</h2>
        <el-button
            v-if="currentPlaylist"
            link
            type="primary"
            @click="editPlaylistName"
        >
            <el-icon :size="18"><EditPen /></el-icon>
        </el-button>
        <span class="score-count">{{ scores.length }} 首简谱</span>
      </div>
      <div class="actions">
        <el-input
            v-model="searchQuery"
            placeholder="搜索简谱..."
            prefix-icon="Search"
            clearable
            style="width: 200px; margin-right: 12px;"
        />
        <el-button
            :type="isBatchMode ? 'primary' : 'default'"
            plain
            size="large"
            @click="toggleBatchMode"
            style="margin-right: 12px;"
        >
            <el-icon><finished /></el-icon> {{ isBatchMode ? '完成管理' : '批量管理' }}
        </el-button>
        <el-select v-if="!isBatchMode" v-model="sortOrder" placeholder="排序方式" size="large" style="width: 150px; margin-right: 12px;">
           <el-option label="按热度排序" value="view_count_desc" />
           <el-option label="最新创建" value="created_at_desc" />
           <el-option label="最早创建" value="created_at_asc" />
           <el-option label="最近点击" value="updated_at_desc" />
        </el-select>
        <el-button v-if="!isBatchMode" type="primary" size="large" @click="$router.push({ path: '/score/create', query: { playlistId: playlistId } })">
          <el-icon><Plus /></el-icon> 添加简谱
        </el-button>
        <el-button v-if="!isBatchMode && currentPlaylist && !currentPlaylist.is_default" type="danger" plain size="large" @click="confirmDeletePlaylist">
          <el-icon><Delete /></el-icon> 删除歌单
        </el-button>

        <div v-if="isBatchMode" class="batch-actions">
             <el-button type="warning" :disabled="selectedScoreIds.length === 0" @click="openMoveDialog">
                 移动到...
             </el-button>
             <el-button type="danger" :disabled="selectedScoreIds.length === 0" @click="confirmBatchDelete">
                 批量删除
             </el-button>
             <span style="margin-left: 10px; color: #666">已选: {{ selectedScoreIds.length }}</span>
        </div>
      </div>
    </div>

    <el-empty v-if="scores.length === 0" description="暂无简谱，快去添加吧！" :image-size="200" />

    <div class="score-grid" v-else>
      <div
        v-for="score in sortedScores"
        :key="score.id"
        class="score-card-wrapper"
        @click="handleCardClick(score)"
      >
        <el-card class="score-card" :class="{ 'is-selected': selectedScoreIds.includes(score.id) }" :body-style="{ padding: '0px' }" shadow="hover">
          <div class="image-container">
              <div v-if="isBatchMode" class="selection-overlay" @click.stop="toggleSelection(score.id)">
                  <el-checkbox :model-value="selectedScoreIds.includes(score.id)" @change="toggleSelection(score.id)" size="large" />
              </div>
              <img v-if="score.cover_path" :src="getImageUrl(score.cover_path)" class="image"/>
              <div v-else class="image-placeholder">
                  <el-icon :size="48"><Picture /></el-icon>
              </div>
              <div class="hover-overlay" v-if="!isBatchMode">
                <el-button type="primary" circle @click.stop="$router.push(`/score/edit/${score.id}`)"><el-icon><Edit /></el-icon></el-button>
                <el-popconfirm title="确定删除这首简谱吗？" @confirm="deleteScore(score.id)" confirm-button-text="删除" cancel-button-text="取消">
                    <template #reference>
                        <el-button type="danger" circle @click.stop><el-icon><Delete /></el-icon></el-button>
                    </template>
                </el-popconfirm>
              </div>
          </div>
          <div class="card-content">
            <h3 class="title" :title="score.title">{{ score.title }}</h3>
            <div class="meta">
               <span class="view-count"><el-icon><View /></el-icon> {{ score.view_count }} 次点击</span>
            </div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- Move Dialog -->
    <el-dialog v-model="showMoveDialog" title="移动到其他歌单" width="400px">
        <el-form>
            <el-form-item label="选择目标歌单">
                <el-select v-model="targetPlaylistId" placeholder="请选择">
                    <el-option
                        v-for="pl in playlistStore.playlists"
                        :key="pl.id"
                        :label="pl.name"
                        :value="pl.id"
                        :disabled="pl.id == playlistId"
                    />
                </el-select>
            </el-form-item>
        </el-form>
        <template #footer>
            <span class="dialog-footer">
                <el-button @click="showMoveDialog = false">取消</el-button>
                <el-button type="primary" @click="confirmBatchMove">确定移动</el-button>
            </span>
        </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePlaylistStore } from '../stores/playlist'
import api from '../api'
import { View, Edit, Delete, Picture, Plus, EditPen, Finished, Search } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const playlistStore = usePlaylistStore()

const scores = ref([])
const searchQuery = ref(localStorage.getItem('songlen_search_query') || '')
const sortOrder = ref(localStorage.getItem('songlen_sort_order') || 'created_at_desc')
const playlistId = computed(() => {
  // 如果是根路径，返回null，让组件处理重定向
  if (route.path === '/') {
    return null
  }
  return route.params.id
})

// Batch Mode State
const isBatchMode = ref(false)
const selectedScoreIds = ref([])
const showMoveDialog = ref(false)
const targetPlaylistId = ref(null)

const toggleBatchMode = () => {
    isBatchMode.value = !isBatchMode.value
    selectedScoreIds.value = [] // Clear selection on toggle
}

const toggleSelection = (id) => {
    const index = selectedScoreIds.value.indexOf(id)
    if (index === -1) {
        selectedScoreIds.value.push(id)
    } else {
        selectedScoreIds.value.splice(index, 1)
    }
}

const handleCardClick = (score) => {
    if (isBatchMode.value) {
        toggleSelection(score.id)
    } else {
        router.push(`/score/${score.id}`)
    }
}

const confirmBatchDelete = () => {
    ElMessageBox.confirm(
        `确定要删除选中的 ${selectedScoreIds.value.length} 首简谱吗？`,
        '批量删除',
        {
            confirmButtonText: '确定删除',
            cancelButtonText: '取消',
            type: 'warning',
        }
    ).then(async () => {
        try {
            const res = await api.post('/scores/batch/delete', { score_ids: selectedScoreIds.value })
            ElMessage.success(`成功删除 ${res.data.count} 首简谱`)
            isBatchMode.value = false
            fetchScores()
        } catch (error) {
            ElMessage.error('批量删除失败')
        }
    })
}

const openMoveDialog = () => {
    targetPlaylistId.value = null
    showMoveDialog.value = true
}

const confirmBatchMove = async () => {
    if (!targetPlaylistId.value) {
        ElMessage.warning('请选择目标歌单')
        return
    }
    try {
        const res = await api.post('/scores/batch/move', {
            score_ids: selectedScoreIds.value,
            target_playlist_id: targetPlaylistId.value
        })
        ElMessage.success(`成功移动 ${res.data.count} 首简谱`)
        showMoveDialog.value = false
        isBatchMode.value = false
        fetchScores()
    } catch (error) {
        ElMessage.error('批量移动失败')
    }
}

const editPlaylistName = () => {
    if (!currentPlaylist.value) return
    ElMessageBox.prompt('请输入新的歌单名称', '修改歌单名称', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputValue: currentPlaylist.value.name,
        inputPattern: /\S/,
        inputErrorMessage: '歌单名称不能为空'
    }).then(async ({ value }) => {
        try {
            await api.put(`/playlists/${currentPlaylist.value.id}`, { name: value })
            ElMessage.success('修改成功')
            playlistStore.fetchPlaylists() // Refresh store
        } catch (error) {
            ElMessage.error('修改失败')
        }
    }).catch(() => {})
}

const currentPlaylist = computed(() => {
    if (!playlistId.value) return null
    return playlistStore.playlists.find(p => p.id == playlistId.value)
})

const sortedScores = computed(() => {
    let list = [...scores.value]

    // Filter by search query
    if (searchQuery.value) {
        const query = searchQuery.value.toLowerCase()
        list = list.filter(score =>
            score.title.toLowerCase().includes(query) ||
            (score.singer && score.singer.toLowerCase().includes(query)) ||
            (score.composer && score.composer.toLowerCase().includes(query))
        )
    }

    switch (sortOrder.value) {
        case 'view_count_desc':
            return list.sort((a, b) => (b.view_count || 0) - (a.view_count || 0))
        case 'created_at_desc':
            return list.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
        case 'created_at_asc':
            return list.sort((a, b) => new Date(a.created_at) - new Date(b.created_at))
        case 'updated_at_desc':
            return list.sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at))
        default:
            return list
    }
})

const currentPlaylistName = computed(() => currentPlaylist.value ? currentPlaylist.value.name : '所有简谱')

const getImageUrl = (path) => {
    if (!path) return ''
    return `${api.defaults.baseURL}/static/${path}`
}

const fetchScores = async () => {
    if (!playlistId.value) return
    try {
        const response = await api.get(`/scores/playlist/${playlistId.value}`)
        scores.value = response.data
    } catch (error) {
        console.error(error)
    }
}

const deleteScore = async (id) => {
    try {
        await api.delete(`/scores/${id}`)
        ElMessage.success('简谱已删除')
        fetchScores()
    } catch (error) {
        ElMessage.error('删除失败')
    }
}

const confirmDeletePlaylist = () => {
    ElMessageBox.confirm(
        '删除歌单后，其下的简谱将自动移动到默认歌单。是否继续？',
        '删除确认',
        {
            confirmButtonText: '确认删除',
            cancelButtonText: '取消',
            type: 'warning',
        }
    ).then(async () => {
        try {
            await playlistStore.deletePlaylist(playlistId.value)
            ElMessage.success('歌单已删除')
            // Redirect to default playlist
            const defaultPl = playlistStore.defaultPlaylist
            if (defaultPl) {
                router.push(`/playlists/${defaultPl.id}`)
            } else {
                router.push('/')
            }
        } catch (error) {
            ElMessage.error('删除失败')
        }
    })
}

watch(playlistId, () => {
    fetchScores()
}, { immediate: true })

// 监听排序方式变化，保存到localStorage
watch(sortOrder, (newSortOrder) => {
    localStorage.setItem('songlen_sort_order', newSortOrder)
})

// 监听搜索查询变化，保存到localStorage
watch(searchQuery, (newSearchQuery) => {
    localStorage.setItem('songlen_search_query', newSearchQuery)
})

// 处理根路径重定向到默认播放列表
onMounted(async () => {
  if (route.path === '/') {
    await playlistStore.fetchPlaylists()
    const defaultPlaylist = playlistStore.defaultPlaylist
    if (defaultPlaylist) {
      router.replace(`/playlists/${defaultPlaylist.id}`)
    } else if (playlistStore.playlists.length > 0) {
      // 如果没有默认播放列表但有其他播放列表，跳转到第一个
      router.replace(`/playlists/${playlistStore.playlists[0].id}`)
    }
  }
})

</script>

<style scoped>
.home {
    padding: 30px 40px;
    max-width: 1600px;
    margin: 0 auto;
}
.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 30px;
}
.title-section {
  display: flex;
  align-items: baseline;
  gap: 15px;
}
.page-title {
  font-size: 28px;
  color: #1a1a1a;
  margin: 0;
  font-weight: 600;
}
.score-count {
  color: #909399;
  font-size: 14px;
}
.actions {
  display: flex;
  align-items: center;
}
.score-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 25px;
}
.score-card {
    border: none;
    border-radius: 12px;
    transition: all 0.3s ease;
    overflow: hidden;
    height: 100%;
}
.score-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 20px rgba(0,0,0,0.08);
}
.score-card.is-selected {
    border: 2px solid #409EFF;
    transform: translateY(-5px);
}
.selection-overlay {
    position: absolute;
    top: 5px;
    right: 5px;
    z-index: 20;
}
/* Ensure checkbox is visible and styled */
.selection-overlay .el-checkbox {
    margin: 0;
    transform: scale(1.2);
}
.selection-overlay .el-checkbox__inner {
    border-width: 2px;
    border-color: #409EFF;
}
.batch-actions {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-left: 10px;
    animation: fadeIn 0.3s;
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateX(-10px); }
    to { opacity: 1; transform: translateX(0); }
}
.image-container {
    width: 100%;
    aspect-ratio: 1;
    background-color: #f5f7fa;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    position: relative;
}
.image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.3s ease;
}
.score-card:hover .image {
    transform: scale(1.05);
}
.image-placeholder {
    color: #c0c4cc;
}
.hover-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0,0,0,0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 15px;
  opacity: 0;
  transition: opacity 0.3s ease;
}
.score-card:hover .hover-overlay {
  opacity: 1;
}
.card-content {
    padding: 16px;
    background: #fff;
}
.title {
    margin: 0 0 8px;
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.meta {
    color: #909399;
    font-size: 13px;
    display: flex;
    align-items: center;
}
.view-count {
    display: flex;
    align-items: center;
    gap: 6px;
}
</style>
