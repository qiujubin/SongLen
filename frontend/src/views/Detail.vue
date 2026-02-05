<template>
  <div class="detail-page" v-loading="loading">
    <div v-if="score" class="score-container">
      <div class="header">
        <h1 class="score-title">{{ score.title }}</h1>
        <el-button type="primary" plain @click="$router.push(`/score/edit/${score.id}`)">
           <el-icon><Edit /></el-icon> 编辑简谱
        </el-button>
      </div>

      <div class="main-layout">
        <!-- Left: Sheet Music -->
        <div class="sheet-section card-shadow">
           <div class="sheet-viewer">
                <!-- Countdown Overlay -->
               <div v-if="showCountdown" class="countdown-overlay">
                   <div class="countdown-number" :key="countdownValue">{{ countdownValue }}</div>
               </div>

               <div v-if="score.sheet_type === 'text'" class="sheet-text-content markdown-body" :style="{ fontSize: sheetFontSize + 'px' }">
                   <div class="sheet-toolbar">
                       <el-button-group size="small">
                           <el-button :icon="ZoomOut" circle @click="adjustFontSize(-2)" title="缩小字号" />
                           <el-button :icon="ZoomIn" circle @click="adjustFontSize(2)" title="放大字号" />
                       </el-button-group>
                   </div>
                   <div
                    v-for="(line, index) in sheetLines"
                    :key="index"
                    :ref="el => { if(el) lineRefs[index] = el }"
                    class="sheet-line"
                    :class="{
                        'active': index === playingLineIndex,
                        'binding-active': isBindingMode && index === bindingCurrentIndex
                    }"
                    @click="onLineClick(index)"
                    v-html="renderLine(line, index)"
                ></div>
               </div>

               <el-image
                 v-else-if="score.sheet_path"
                 :src="getImageUrl(score.sheet_path)"
                 :preview-src-list="[getImageUrl(score.sheet_path)]"
                 fit="contain"
                 class="sheet-img"
               />
               <el-empty v-else description="暂无乐谱内容" />
           </div>
        </div>

        <!-- Right: Info & Player -->
        <div class="info-section">
            <el-card class="info-card card-shadow" :body-style="{ padding: '20px' }">
                <template #header>
                    <div class="card-header">
                        <span><el-icon><InfoFilled /></el-icon> 基本信息</span>
                    </div>
                </template>
                <div class="info-grid">
                    <div class="info-item">
                        <span class="label">歌手:</span>
                        <span class="value">{{ score.singer || '-' }}</span>
                    </div>
                    <div class="info-item">
                        <span class="label">作曲:</span>
                        <span class="value">{{ score.composer || '-' }}</span>
                    </div>
                    <div class="info-item">
                        <span class="label">作词:</span>
                        <span class="value">{{ score.lyricist || '-' }}</span>
                    </div>
                </div>

                <div class="notes-section" v-if="score.notes">
                    <div class="label">备注/心得:</div>
                    <div class="notes-content">{{ score.notes }}</div>
                </div>
            </el-card>

            <el-card class="player-card card-shadow" :body-style="{ padding: '20px' }">
                <template #header>
                    <div class="card-header">
                        <span><el-icon><Headset /></el-icon> 练习播放器</span>
                        <div style="margin-left: auto; display: flex; gap: 10px;">
                            <el-button
                                type="warning"
                                size="small"
                                plain
                                @click="showMetronome = !showMetronome"
                            >
                                <el-icon><Timer /></el-icon> 节拍器
                            </el-button>
                            <el-button
                                v-if="score.sheet_type === 'text'"
                                type="primary"
                                size="small"
                                :plain="!isBindingMode"
                                @click="toggleBindingMode"
                            >
                                {{ isBindingMode ? '退出绑定' : '绑定模式' }}
                            </el-button>
                        </div>
                    </div>
                </template>

                <div v-if="showMetronome" class="metronome-panel">
                    <div class="metronome-header">节拍器</div>
                    <div class="metronome-controls">
                         <div class="bpm-control">
                            <el-input-number v-model="bpm" :min="30" :max="240" size="small" @change="updateMetronome" />
                            <span class="bpm-label">BPM</span>
                         </div>
                         <el-button
                            :type="isMetronomePlaying ? 'danger' : 'success'"
                            size="small"
                            circle
                            @click="toggleMetronome"
                        >
                            <el-icon v-if="isMetronomePlaying"><VideoPause /></el-icon>
                            <el-icon v-else><VideoPlay /></el-icon>
                         </el-button>
                    </div>
                </div>

                <div class="track-selector">
                    <el-radio-group v-model="currentTrackType" size="default">
                        <el-radio-button label="original" :disabled="!score.audio_original_path">原曲</el-radio-button>
                        <el-radio-button label="backing" :disabled="!score.audio_backing_path">伴奏</el-radio-button>
                        <el-radio-button label="instrument" :disabled="!score.audio_instrument_path">示范</el-radio-button>
                    </el-radio-group>
                </div>

                <div class="audio-wrapper">
                    <audio
                        ref="audioRef"
                        :src="currentAudioUrl"
                        controls
                        class="audio-element"
                        @timeupdate="checkLoop"
                        @loadedmetadata="onAudioLoaded"
                        @play="onPlay"
                    ></audio>
                </div>

                <div class="playback-controls">
                    <div class="control-row">
                        <span class="control-label">倍速播放:</span>
                        <el-select v-model="playbackRate" size="small" style="width: 100px" @change="updateRate">
                            <el-option label="0.5x (慢)" :value="0.5" />
                            <el-option label="0.75x" :value="0.75" />
                            <el-option label="1.0x (正常)" :value="1.0" />
                            <el-option label="1.25x" :value="1.25" />
                            <el-option label="1.5x (快)" :value="1.5" />
                        </el-select>
                    </div>

                    <div class="control-row">
                        <span class="control-label">音量:</span>
                        <el-slider v-model="volume" :min="0" :max="100" size="small" style="width: 150px" @input="updateVolume"></el-slider>
                    </div>

                    <div class="control-row">
                        <span class="control-label">微调:</span>
                        <el-button-group size="small">
                            <el-button @click="adjustCurrentTime(-1)">-1s</el-button>
                            <el-button @click="adjustCurrentTime(1)">+1s</el-button>
                        </el-button-group>
                    </div>

                    <div class="control-row">
                         <el-checkbox v-model="autoSkipInterlude" label="自动跳过间奏 (>10s)" size="small" />
                    </div>

                    <div v-if="currentInterlude" class="interlude-status">
                        <el-alert
                            type="info"
                            :closable="false"
                            show-icon
                        >
                            <template #title>
                                <span>间奏中... </span>
                                <el-button size="small" type="primary" link @click="skipInterlude">
                                    立即跳过 <el-icon><DArrowRight /></el-icon>
                                </el-button>
                            </template>
                        </el-alert>
                    </div>

                    <div class="control-row loop-controls">
                        <el-button-group>
                            <el-button size="small" @click="setLoopPoint('A')" :type="loopA !== null ? 'primary' : ''">设定 A点</el-button>
                            <el-button size="small" @click="setLoopPoint('B')" :type="loopB !== null ? 'primary' : ''">设定 B点</el-button>
                        </el-button-group>
                        <el-button size="small" @click="clearLoop" :disabled="loopA === null && loopB === null">清除循环</el-button>
                    </div>

                    <div v-if="loopA !== null || loopB !== null" class="loop-status">
                        <el-tag size="small" effect="plain">
                            循环区间: {{ formatTime(loopA) }} - {{ formatTime(loopB) }}
                        </el-tag>
                    </div>
                </div>

                <div v-if="isBindingMode" class="binding-controls">
                    <div class="binding-header">
                        绑定控制
                        <el-icon style="float: right; cursor: pointer" @click="toggleBindingMode"><Close /></el-icon>
                    </div>
                    <div class="binding-info">
        当前行: {{ bindingCurrentIndex + 1 }} / {{ sheetLines.length }}
    </div>
    <div class="binding-actions">
                        <el-button-group style="display: flex; width: 100%;">
                            <el-button type="primary" style="flex: 1;" @click="recordStartTime">
                                <el-icon style="margin-right: 4px"><Timer /></el-icon> 始
                            </el-button>
                            <el-button type="primary" style="flex: 1;" @click="recordEndTime">
                                <el-icon style="margin-right: 4px"><Check /></el-icon> 终 (自动到下一句)
                            </el-button>
                        </el-button-group>
                    </div>
                    <div class="binding-fine-tune" v-if="syncData[bindingCurrentIndex]">
                        <div class="tune-row">
                            <span>开始: {{ formatTime(syncData[bindingCurrentIndex].start) }}
                                <el-tag v-if="syncData[bindingCurrentIndex].autoStart" size="small" type="info" style="margin-left: 8px;">自动</el-tag>
                            </span>
                            <el-button-group size="small">
                                <el-button @click="adjustTime('start', -1)">-1s</el-button>
                                <el-button @click="adjustTime('start', -0.1)">-0.1s</el-button>
                                <el-button @click="adjustTime('start', 0.1)">+0.1s</el-button>
                                <el-button @click="adjustTime('start', 1)">+1s</el-button>
                            </el-button-group>
                        </div>
                        <div class="tune-row">
                            <span>结束: {{ formatTime(syncData[bindingCurrentIndex].end) }}</span>
                            <el-button-group size="small">
                                <el-button @click="adjustTime('end', -1)">-1s</el-button>
                                <el-button @click="adjustTime('end', -0.1)">-0.1s</el-button>
                                <el-button @click="adjustTime('end', 0.1)">+0.1s</el-button>
                                <el-button @click="adjustTime('end', 1)">+1s</el-button>
                            </el-button-group>
                        </div>
                    </div>
                    <div class="binding-save">
                        <el-button type="success" style="width: 100%; margin-bottom: 10px;" @click="saveSyncData">保存同步信息</el-button>
                    </div>

                    <div class="binding-import">
                        <el-dropdown trigger="click" @command="importSyncData">
                            <el-button type="warning" plain style="width: 100%">
                                从其他音轨导入 <el-icon class="el-icon--right"><arrow-down /></el-icon>
                            </el-button>
                            <template #dropdown>
                                <el-dropdown-menu>
                                    <el-dropdown-item command="original" :disabled="currentTrackType === 'original' || !score.sync_original">导入 原曲 数据</el-dropdown-item>
                                    <el-dropdown-item command="backing" :disabled="currentTrackType === 'backing' || !score.sync_backing">导入 伴奏 数据</el-dropdown-item>
                                    <el-dropdown-item command="instrument" :disabled="currentTrackType === 'instrument' || !score.sync_instrument">导入 示范 数据</el-dropdown-item>
                                </el-dropdown-menu>
                            </template>
                        </el-dropdown>
                    </div>
                </div>
            </el-card>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'
import { Edit, InfoFilled, Headset, Timer, VideoPlay, VideoPause, Check, Close, DArrowRight, ArrowDown, ZoomIn, ZoomOut } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const route = useRoute()
const score = ref(null)
const loading = ref(true)
const audioRef = ref(null)

// Player State
const currentTrackType = ref('original')
const playbackRate = ref(1.0)
const volume = ref(100)
const loopA = ref(null)
const loopB = ref(null)
const autoSkipInterlude = ref(false)
const currentInterlude = ref(null) // { targetTime: number } or null
const playUntilTime = ref(null)
const isProgrammaticPlay = ref(false)

// Countdown State
const countdownValue = ref(0)
const showCountdown = ref(false)

// Metronome State
const showMetronome = ref(false)
const bpm = ref(90)
const isMetronomePlaying = ref(false)
let metronomeInterval = null
let audioContext = null

// Practice Mode State
const isBindingMode = ref(false)
const bindingCurrentIndex = ref(0)
const playingLineIndex = ref(-1)
const syncData = ref([]) // Array of { start: null, end: null }
const lineRefs = ref([])

const scrollToLine = (index) => {
    nextTick(() => {
        const el = lineRefs.value[index]
        if (el) {
            el.scrollIntoView({ behavior: 'smooth', block: 'center' })
        }
    })
}

watch(playingLineIndex, (newVal) => {
    if (newVal >= 0) scrollToLine(newVal)
})

watch(bindingCurrentIndex, (newVal) => {
    if (isBindingMode.value) scrollToLine(newVal)
})

const getImageUrl = (path) => {
    if (!path) return ''
    if (path.startsWith('http://') || path.startsWith('https://')) return path
    return `${api.defaults.baseURL}/static/${path}`
}

const currentAudioUrl = computed(() => {
    if (!score.value) return ''
    if (currentTrackType.value === 'original') return getImageUrl(score.value.audio_original_path)
    if (currentTrackType.value === 'backing') return getImageUrl(score.value.audio_backing_path)
    if (currentTrackType.value === 'instrument') return getImageUrl(score.value.audio_instrument_path)
    return ''
})

const sheetLines = computed(() => {
    if (!score.value || score.value.sheet_type !== 'text' || !score.value.sheet_text) return []
    // Split by newline
    return score.value.sheet_text.split('\n')
})

const sheetFontSize = ref(16)
const adjustFontSize = (delta) => {
    let newSize = sheetFontSize.value + delta
    if (newSize < 12) newSize = 12
    if (newSize > 40) newSize = 40
    sheetFontSize.value = newSize
}

const isSharpKey = computed(() => {
    if (sheetLines.value.length === 0) return false
    const firstLine = sheetLines.value[0].trim()
    // Check if first line contains 1=#
    return firstLine.includes('1=#')
})

const renderJianpu = (text) => {
    let html = ''
    let octave = 0 // 0: normal, -1: low (parens), 1: high (brackets)
    let accidental = null // null, '#', 'b'

    // Simple parser
    for (let i = 0; i < text.length; i++) {
        const char = text[i]

        if (char === '(' || char === '（') {
            octave = -1
        } else if (char === ')' || char === '）') {
            octave = 0
        } else if (char === '[' || char === '【') {
            octave = 1
        } else if (char === ']' || char === '】') {
            octave = 0
        } else if (char === '#') {
            accidental = '#'
            // html += '<span class="jp-accidental">#</span>' // Hide accidental display
        } else if (char === 'b') {
            accidental = 'b'
            // html += '<span class="jp-accidental">b</span>' // Hide accidental display
        } else if (/[1-7]/.test(char)) {
            // Determine color
            let colorClass = 'jp-black'
            if (isSharpKey.value) {
                // Sharp Key Mode (1=#C)
                // Normal -> Blue, b -> Black
                if (accidental === 'b') {
                    colorClass = 'jp-black'
                } else {
                    colorClass = 'jp-blue'
                }
            } else {
                // Normal Key Mode (1=C)
                // Normal -> Black, # -> Blue
                if (accidental === '#') {
                    colorClass = 'jp-blue'
                } else {
                    colorClass = 'jp-black'
                }
            }

            // Determine dot
            let dotClass = ''
            if (octave === -1) dotClass = 'jp-dot-below'
            else if (octave === 1) dotClass = 'jp-dot-above'

            html += `<span class="jp-note ${colorClass} ${dotClass}">${char}</span>`

            accidental = null // Reset accidental
        } else {
            // Escape HTML chars if necessary, but keep structure
            if (char === '<') html += '&lt;'
            else if (char === '>') html += '&gt;'
            else html += char
        }
    }
    return html
}

const renderLine = (text, index) => {
    if (!text || text.trim() === '') return '&nbsp;'

    // Check if it's the first line and looks like metadata "1=..."
    if (index === 0 && (text.includes('1=') || text.includes('1 ='))) {
         return `<span class="jp-metadata">${text}</span>`
    }

    return renderJianpu(text)
}

const loadSyncData = () => {
    if (!score.value) return

    let rawData = []
    if (currentTrackType.value === 'original') rawData = score.value.sync_original
    else if (currentTrackType.value === 'backing') rawData = score.value.sync_backing
    else if (currentTrackType.value === 'instrument') rawData = score.value.sync_instrument

    // Initialize syncData to match sheetLines length
    const lines = sheetLines.value
    syncData.value = lines.map((_, index) => {
        if (rawData && rawData[index]) {
            return {
                start: rawData[index].start || null,
                end: rawData[index].end || null,
                autoStart: false // 标记开始时间是否是自动设置的
            }
        }
        return { start: null, end: null, autoStart: false }
    })
}

const fetchScore = async () => {
    loading.value = true
    try {
        const response = await api.get(`/scores/${route.params.id}`)
        score.value = response.data

        // Auto-select first available track
        if (score.value.audio_original_path) currentTrackType.value = 'original'
        else if (score.value.audio_backing_path) currentTrackType.value = 'backing'
        else if (score.value.audio_instrument_path) currentTrackType.value = 'instrument'

        loadSyncData()

        // Register view
        api.post(`/scores/${route.params.id}/view`)
    } catch (error) {
        console.error(error)
    } finally {
        loading.value = false
    }
}

const toggleMetronome = () => {
    if (isMetronomePlaying.value) {
        stopMetronome()
    } else {
        startMetronome()
    }
}

const startMetronome = () => {
    if (!audioContext) {
        audioContext = new (window.AudioContext || window.webkitAudioContext)()
    }

    isMetronomePlaying.value = true
    const interval = (60 / bpm.value) * 1000

    playClick() // Play immediately
    metronomeInterval = setInterval(() => {
        playClick()
    }, interval)
}

const stopMetronome = () => {
    isMetronomePlaying.value = false
    if (metronomeInterval) {
        clearInterval(metronomeInterval)
        metronomeInterval = null
    }
}

const updateMetronome = () => {
    if (isMetronomePlaying.value) {
        stopMetronome()
        startMetronome()
    }
}

const playClick = () => {
    if (!audioContext) return

    const osc = audioContext.createOscillator()
    const gain = audioContext.createGain()

    osc.connect(gain)
    gain.connect(audioContext.destination)

    osc.frequency.value = 1000
    gain.gain.value = 0.5

    osc.start(audioContext.currentTime)
    osc.stop(audioContext.currentTime + 0.1)
}

// Binding Logic
const toggleBindingMode = () => {
    isBindingMode.value = !isBindingMode.value
    if (isBindingMode.value) {
        // Reset or prepare binding
        if (bindingCurrentIndex.value >= sheetLines.value.length) {
            bindingCurrentIndex.value = 0
        }
    }
}

const recordStartTime = () => {
    if (!audioRef.value) return
    const currentTime = audioRef.value.currentTime
    if (bindingCurrentIndex.value < syncData.value.length) {
        syncData.value[bindingCurrentIndex.value].start = currentTime
        syncData.value[bindingCurrentIndex.value].autoStart = false // 手动设置，清除自动标记
        // If end time is before start time (invalid), clear it
        if (syncData.value[bindingCurrentIndex.value].end !== null && syncData.value[bindingCurrentIndex.value].end < currentTime) {
            syncData.value[bindingCurrentIndex.value].end = null
        }
    }
}

const recordEndTime = () => {
    if (!audioRef.value) return
    const currentTime = audioRef.value.currentTime
    if (bindingCurrentIndex.value < syncData.value.length) {
        syncData.value[bindingCurrentIndex.value].end = currentTime

        // Move to next line
        if (bindingCurrentIndex.value < sheetLines.value.length - 1) {
            const nextIndex = bindingCurrentIndex.value + 1

            // 智能设置下一行的开始时间：如果下一行还没有设置开始时间，自动使用当前行的结束时间
            if (syncData.value[nextIndex].start === null) {
                syncData.value[nextIndex].start = currentTime
                syncData.value[nextIndex].autoStart = true // 标记为自动设置
            }

            bindingCurrentIndex.value = nextIndex
            // Auto-scroll to next line if needed?
        }
    }
}

const adjustTime = (type, delta) => {
    const idx = bindingCurrentIndex.value
    if (idx >= syncData.value.length) return

    if (type === 'start' && syncData.value[idx].start !== null) {
        syncData.value[idx].start = Math.max(0, syncData.value[idx].start + delta)
    } else if (type === 'end' && syncData.value[idx].end !== null) {
        syncData.value[idx].end = Math.max(0, syncData.value[idx].end + delta)
    }
}

const saveSyncData = async () => {
    try {
        // 清理数据，移除前端特有的autoStart字段
        const cleanSyncData = syncData.value.map(item => ({
            start: item.start,
            end: item.end
        }))

        const payload = {}
        if (currentTrackType.value === 'original') payload.sync_original = cleanSyncData
        else if (currentTrackType.value === 'backing') payload.sync_backing = cleanSyncData
        else if (currentTrackType.value === 'instrument') payload.sync_instrument = cleanSyncData

        await api.put(`/scores/${score.value.id}/sync`, payload)

        // Update local score data (也使用清理后的数据)
        if (currentTrackType.value === 'original') score.value.sync_original = cleanSyncData
        else if (currentTrackType.value === 'backing') score.value.sync_backing = cleanSyncData
        else if (currentTrackType.value === 'instrument') score.value.sync_instrument = cleanSyncData

        ElMessage.success('同步数据已保存')
        isBindingMode.value = false
    } catch (error) {
        console.error(error)
        ElMessage.error('保存失败')
    }
}

const importSyncData = (sourceType) => {
    let sourceData = []
    if (sourceType === 'original') sourceData = score.value.sync_original
    else if (sourceType === 'backing') sourceData = score.value.sync_backing
    else if (sourceType === 'instrument') sourceData = score.value.sync_instrument

    if (sourceData && sourceData.length > 0) {
        // Deep copy
        syncData.value = sheetLines.value.map((_, index) => {
            if (sourceData[index]) {
                return {
                    start: sourceData[index].start || null,
                    end: sourceData[index].end || null,
                    autoStart: false
                }
            }
            return { start: null, end: null, autoStart: false }
        })
        ElMessage.success('导入成功，请记得保存')
    }
}

const onLineClick = (index) => {
    if (isBindingMode.value) {
        bindingCurrentIndex.value = index
        // Optional: seek audio to start time of this line if it exists
        if (syncData.value[index].start !== null && audioRef.value) {
            audioRef.value.currentTime = syncData.value[index].start
        }
    } else {
        // Play specific segment
        const lineData = syncData.value[index]
        if (lineData && lineData.start !== null && audioRef.value) {
            audioRef.value.currentTime = lineData.start
            if (lineData.end !== null) {
                playUntilTime.value = lineData.end
            } else {
                playUntilTime.value = null
            }

            isProgrammaticPlay.value = true
            audioRef.value.play()
        }
    }
}

// Player Logic
const onPlay = () => {
    if (!isProgrammaticPlay.value) {
        // User manually clicked play, clear any segment restriction
        playUntilTime.value = null
    }
    // Reset flag
    isProgrammaticPlay.value = false
}

// Keyboard Shortcuts
const handleKeydown = (e) => {
    // Ignore if typing in an input
    if (['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return

    if (e.code === 'Space') {
        e.preventDefault()
        if (audioRef.value) {
            if (audioRef.value.paused) audioRef.value.play()
            else audioRef.value.pause()
        }
    } else if (e.code === 'ArrowLeft') {
        e.preventDefault()
        if (audioRef.value) audioRef.value.currentTime = Math.max(0, audioRef.value.currentTime - 5)
    } else if (e.code === 'ArrowRight') {
        e.preventDefault()
        if (audioRef.value) audioRef.value.currentTime = Math.min(audioRef.value.duration, audioRef.value.currentTime + 5)
    } else if (e.code === 'ArrowUp') {
        e.preventDefault()
        volume.value = Math.min(100, volume.value + 10)
        updateVolume()
    } else if (e.code === 'ArrowDown') {
        e.preventDefault()
        volume.value = Math.max(0, volume.value - 10)
        updateVolume()
    } else if (e.key.toLowerCase() === 'm') {
        toggleMetronome()
    }
}

const updateRate = () => {
    if (audioRef.value) {
        audioRef.value.playbackRate = playbackRate.value
    }
}

const updateVolume = () => {
    if (audioRef.value) {
        audioRef.value.volume = volume.value / 100
    }
}

const onAudioLoaded = () => {
    updateRate()
    updateVolume()
}

const setLoopPoint = (point) => {
    if (!audioRef.value) return
    if (point === 'A') {
        loopA.value = audioRef.value.currentTime
    } else {
        loopB.value = audioRef.value.currentTime
    }
}

const clearLoop = () => {
    loopA.value = null
    loopB.value = null
}

const skipInterlude = () => {
    if (currentInterlude.value && audioRef.value) {
        audioRef.value.currentTime = currentInterlude.value.targetTime
    }
}

const checkInterlude = (currentTime) => {
    // Determine if we are in an interlude
    // Interlude: > 10s gap between segments
    // Intro: 0 to first segment start
    // Middle: prev.end to next.start
    // Outro: last.end to duration (we treat it as skip to end?)

    // We iterate to find where we are
    // This could be optimized but linear scan is fine for small N

    const threshold = 10 // seconds
    const leadTime = 3 // seconds before next start

    let foundInterlude = null

    // 1. Check Intro
    const firstLine = syncData.value.find(l => l.start !== null)
    if (firstLine) {
        if (currentTime < firstLine.start && firstLine.start > threshold) {
            // In intro gap
             // Check if we are really "in" the gap (e.g. at 0s, and start is at 20s)
             // We consider "interlude" if remaining time > leadTime
             if (firstLine.start - currentTime > leadTime + 1) { // +1 buffer
                 foundInterlude = { targetTime: Math.max(0, firstLine.start - leadTime) }
             }
        }
    }

    // 2. Check Middle Gaps
    // We need to find if we are between two bound lines
    // Find the last finished line
    // Filter lines that have valid sync
    const validLines = syncData.value.filter(l => l.start !== null && l.end !== null)

    for (let i = 0; i < validLines.length - 1; i++) {
        const currentLine = validLines[i]
        const nextLine = validLines[i+1]

        if (currentTime > currentLine.end && currentTime < nextLine.start) {
            // In gap
            const gapDuration = nextLine.start - currentLine.end
            if (gapDuration > threshold) {
                // Check if we are far enough from next start
                if (nextLine.start - currentTime > leadTime + 1) {
                    foundInterlude = { targetTime: Math.max(0, nextLine.start - leadTime) }
                }
            }
            break // Found our place
        }
    }

    // 3. Check Outro (User said "beginning and end parts also count")
    // "Interlude skip to 3 seconds before next part starts"
    // For Outro, there is no next part.
    // "Each interlude ... (beginning and end ... also count)"
    // If it's outro, maybe just let it be? Or skip to end?
    // Usually "skip interlude" implies getting to the music.
    // If we are at the end, maybe we just stop?
    // Let's implement Intro and Middle first as they are well defined.
    // For Outro, if gap > 10s after last line, maybe user wants to finish?
    // Let's assume Outro skip means jump to end of file? Or just ignore.
    // User: "skip to next part start - 3s". Outro has no next part.
    // I will ignore Outro auto-skip for now unless user clarifies or I assume "Skip to End".
    // Wait, "beginning and end ... also count".
    // Maybe "end" means if there is a long silence at the end, just finish the song?
    // I will add logic: if in Outro > 10s, skip to (duration - 0.5s) to finish.

    if (!foundInterlude && validLines.length > 0) {
        const lastLine = validLines[validLines.length - 1]
        if (audioRef.value && currentTime > lastLine.end) {
             const duration = audioRef.value.duration
             if (duration && (duration - lastLine.end > threshold)) {
                 if (duration - currentTime > 5) { // If more than 5s left
                     foundInterlude = { targetTime: duration - 1 } // Skip to near end
                 }
             }
        }
    }

    currentInterlude.value = foundInterlude

    if (foundInterlude && autoSkipInterlude.value) {
        // Auto skip
        skipInterlude()
    }
}

const checkCountdown = (currentTime) => {
    // Logic: Find next segment start. If gap > 3s, and time remaining <= 3s, show countdown.

    // 1. Find next line that starts after current time
    // We only care about lines with valid start time
    const validLines = syncData.value.filter(l => l.start !== null)

    const nextLineIndex = validLines.findIndex(l => l.start > currentTime)

    if (nextLineIndex !== -1) {
        const nextLine = validLines[nextLineIndex]
        const nextStart = nextLine.start

        // Calculate gap duration
        let gapDuration = 0
        let threshold = 10.0 // Default for Interlude

        if (nextLineIndex === 0) {
            // Intro
            gapDuration = nextStart
            threshold = 3.0 // Special for Intro
        } else {
            // Middle
            const prevLine = validLines[nextLineIndex - 1]
            if (prevLine.end !== null) {
                gapDuration = nextStart - prevLine.end
            }
        }

        if (gapDuration > threshold) {
            const timeLeft = nextStart - currentTime
            // Show countdown when 3 seconds or less remain
            if (timeLeft <= 3.1 && timeLeft > 0.0) {
                const val = Math.ceil(timeLeft)
                if (val <= 3 && val >= 1) {
                    if (val !== countdownValue.value) {
                        countdownValue.value = val
                    }
                    showCountdown.value = true
                    return
                }
            }
        }
    }

    showCountdown.value = false
}

const checkLoop = () => {
    if (audioRef.value) {
        const currentTime = audioRef.value.currentTime
        checkInterlude(currentTime)
        checkCountdown(currentTime)

        // Check Segment Play limit
        if (playUntilTime.value !== null) {
            if (currentTime >= playUntilTime.value) {
                audioRef.value.pause()
                playUntilTime.value = null // Clear it so next play is normal
                return // Stop checking loop
            }
        }

        if (loopA.value !== null && loopB.value !== null) {
            if (currentTime >= loopB.value) {
                audioRef.value.currentTime = loopA.value
            }
        }
    }
    updatePlayingLine()
}

// Cleanup metronome
import { onBeforeUnmount } from 'vue'
onBeforeUnmount(() => {
    window.removeEventListener('keydown', handleKeydown)
    stopMetronome()
    if (audioContext) {
        audioContext.close()
    }
})

const updatePlayingLine = () => {
    if (!audioRef.value || !syncData.value.length) return
    const currentTime = audioRef.value.currentTime

    const index = syncData.value.findIndex(item => {
        if (item.start !== null && item.end !== null) {
            return currentTime >= item.start && currentTime <= item.end
        }
        return false
    })

    playingLineIndex.value = index
}

const adjustCurrentTime = (delta) => {
    if (audioRef.value) {
        let newTime = audioRef.value.currentTime + delta
        if (newTime < 0) newTime = 0
        if (audioRef.value.duration && newTime > audioRef.value.duration) {
             newTime = audioRef.value.duration
        }
        audioRef.value.currentTime = newTime
    }
}

const formatTime = (seconds) => {
    if (seconds === null) return '--'
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    // Show milliseconds for better precision
    const ms = Math.floor((seconds % 1) * 100)
    return `${mins}:${secs.toString().padStart(2, '0')}.${ms.toString().padStart(2, '0')}`
}

watch(currentTrackType, () => {
    // Maintain playback position when switching tracks
    const currentTime = audioRef.value ? audioRef.value.currentTime : 0
    const wasPlaying = audioRef.value ? !audioRef.value.paused : false

    loadSyncData()

    // Wait for DOM update
    setTimeout(() => {
        if (audioRef.value) {
            audioRef.value.currentTime = currentTime
            audioRef.value.playbackRate = playbackRate.value
            if (wasPlaying) audioRef.value.play()
        }
    }, 100)
})

onMounted(() => {
    fetchScore()
    window.addEventListener('keydown', handleKeydown)
})
</script>

<style scoped>
.detail-page {
    height: 100%;
    display: flex;
    flex-direction: column;
}
.score-container {
    height: 100%;
    display: flex;
    flex-direction: column;
    padding: 20px 40px;
    box-sizing: border-box;
    max-width: 1600px;
    margin: 0 auto;
    width: 100%;
}
.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 25px;
    border-bottom: 1px solid #eee;
    padding-bottom: 15px;
}
.score-title {
    font-size: 24px;
    margin: 0;
    color: #303133;
}
.main-layout {
    display: flex;
    flex: 1;
    gap: 30px;
    min-height: 0; /* Important for flex scrolling */
}
.card-shadow {
    box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    border: 1px solid #ebeef5;
    border-radius: 8px;
    background: #fff;
}
.sheet-section {
    flex: 2;
    overflow: auto;
    display: flex;
    justify-content: center;
    padding: 30px;
    background: #fdfdfd;
}
.sheet-viewer {
    width: 100%;
    max-width: 1000px;
    position: relative;
}
.sheet-img {
    width: 100%;
    display: block;
    border-radius: 4px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.info-section {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 20px;
    min-width: 350px;
    overflow-y: auto;
}
.info-card, .player-card {
    border: none;
}
.card-header {
    font-weight: bold;
    font-size: 16px;
    color: #303133;
    display: flex;
    align-items: center;
    gap: 8px;
}
.info-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 15px;
    margin-bottom: 25px;
}
.info-item {
    display: flex;
    align-items: center;
}
.label {
    width: 50px;
    color: #909399;
    margin-right: 10px;
}
.value {
    color: #303133;
    font-weight: 500;
}
.notes-section {
    border-top: 1px solid #f5f7fa;
    padding-top: 15px;
}
.notes-section .label {
    width: auto;
    margin-bottom: 8px;
}
.notes-content {
    color: #606266;
    line-height: 1.6;
    font-size: 14px;
    white-space: pre-wrap;
}

.metronome-panel {
    background: #f0f9eb;
    border: 1px solid #e1f3d8;
    padding: 10px;
    margin-bottom: 15px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.metronome-header {
    font-weight: bold;
    color: #67c23a;
}
.metronome-controls {
    display: flex;
    align-items: center;
    gap: 15px;
}
.bpm-control {
    display: flex;
    align-items: center;
    gap: 5px;
}
.bpm-label {
    font-size: 12px;
    color: #606266;
}

/* Audio Player Styles */
.track-selector {
    display: flex;
    justify-content: center;
    margin-bottom: 20px;
}
.audio-wrapper {
    margin-bottom: 25px;
    display: flex;
    justify-content: center;
}
.audio-element {
    width: 100%;
    outline: none;
}
.playback-controls {
    display: flex;
    flex-direction: column;
    gap: 15px;
    background: #f8f9fa;
    padding: 15px;
    border-radius: 8px;
}
.control-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.control-label {
    font-size: 14px;
    color: #606266;
}
.loop-controls {
    justify-content: space-between;
}
.loop-status {
    display: flex;
    justify-content: center;
    margin-top: 5px;
}

/* Sheet Text Styles */
.sheet-viewer {
    position: relative;
    min-height: 200px;
}
.sheet-text-content {
    position: relative;
    line-height: 1.8;
    color: #333;
    padding: 40px;
    background: #fff;
    border-radius: 4px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.05);
    width: 100%;
    box-sizing: border-box;
}
.sheet-toolbar {
    position: absolute;
    top: 10px;
    right: 10px;
    z-index: 10;
    opacity: 0.2;
    transition: opacity 0.3s;
    font-size: 14px; /* Fix toolbar font size so buttons don't scale with sheet music */
}
.sheet-text-content:hover .sheet-toolbar {
    opacity: 1;
}
.sheet-text-content :deep(h1),
.sheet-text-content :deep(h2),
.sheet-text-content :deep(h3) {
    margin-top: 1.5em;
    margin-bottom: 0.8em;
    color: #303133;
    font-weight: 600;
}
.sheet-text-content :deep(p) {
    margin-bottom: 1.2em;
}
.sheet-text-content :deep(ul),
.sheet-text-content :deep(ol) {
    padding-left: 25px;
    margin-bottom: 1.2em;
}
.sheet-text-content :deep(code) {
    background-color: #f0f2f5;
    padding: 2px 6px;
    border-radius: 4px;
    font-family: Consolas, monospace;
    color: #e6a23c;
}
.sheet-text-content :deep(pre) {
    background-color: #f5f7fa;
    padding: 15px;
    border-radius: 6px;
    overflow-x: auto;
    margin-bottom: 1.5em;
}
.sheet-text-content :deep(blockquote) {
    margin: 0 0 1.2em;
    padding: 10px 20px;
    border-left: 4px solid #e6e6e6;
    color: #666;
    background-color: #fafafa;
}

/* Jianpu (Numbered Musical Notation) Styles */
.sheet-text-content :deep(.jp-note) {
    position: relative;
    display: inline-block;
    font-weight: bold;
    font-family: 'Times New Roman', serif;
    font-size: 1.1em;
    margin: 0 0px;
    line-height: 1.5;
    padding: 0 1px;
}

.sheet-text-content :deep(.jp-blue) {
    color: #1E90FF;
}

.sheet-text-content :deep(.jp-black) {
    color: #303133;
}

.sheet-text-content :deep(.jp-dot-above::after) {
    content: '';
    position: absolute;
    top: 0.1em;
    left: 50%;
    transform: translateX(-50%);
    width: 0.2em;
    height: 0.2em;
    background-color: currentColor;
    border-radius: 50%;
}

.sheet-text-content :deep(.jp-dot-below::after) {
    content: '';
    position: absolute;
    bottom: 0.1em;
    left: 50%;
    transform: translateX(-50%);
    width: 0.2em;
    height: 0.2em;
    background-color: currentColor;
    border-radius: 50%;
}

.sheet-text-content :deep(.jp-accidental) {
    font-size: 0.8em;
    vertical-align: super;
    margin-right: 1px;
    color: #606266;
}

.sheet-text-content :deep(.jp-metadata) {
    font-weight: bold;
    color: #303133;
    font-size: 1.1em;
    margin-bottom: 10px;
    display: block;
}

/* Binding Styles */
.sheet-line {
    padding: 8px 12px;
    margin-bottom: 4px;
    border-radius: 4px;
    transition: all 0.2s ease;
    cursor: pointer;
    text-align: center;
}
.sheet-line:hover {
    background-color: #f5f7fa;
}
.sheet-line.active {
    background-color: #e6f7ff;
    font-weight: bold;
    font-size: 1.2em;
}
.sheet-line.binding-active {
    background-color: #fdf6ec;
    border: 1px dashed #e6a23c;
    font-weight: bold;
    font-size: 1.2em;
}
.binding-controls {
    margin-top: 20px;
    padding: 15px;
    background: #fff8e6;
    border: 1px solid #faecd8;
    border-radius: 8px;
}
.binding-header {
    font-weight: bold;
    color: #e6a23c;
    margin-bottom: 10px;
    text-align: center;
}
.binding-info {
    text-align: center;
    margin-bottom: 10px;
    color: #606266;
    font-size: 14px;
}
.binding-actions {
    margin-bottom: 15px;
}
.binding-fine-tune {
    margin-bottom: 15px;
    background: #fff;
    padding: 10px;
    border-radius: 4px;
}
.tune-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    font-size: 13px;
    color: #606266;
}
.tune-row:last-child {
    margin-bottom: 0;
}

/* Countdown Animation */
.countdown-overlay {
    position: absolute;
    top: 30%; /* Position slightly above center to not obscure too much */
    left: 50%;
    transform: translate(-50%, -50%);
    z-index: 1000;
    pointer-events: none;
}

.countdown-number {
    font-size: 100px;
    font-weight: 900;
    color: #ff6b6b;
    text-shadow: 2px 2px 8px rgba(255, 255, 255, 0.8), 0 0 20px rgba(255, 107, 107, 0.4);
    font-family: 'Arial Black', sans-serif;
    animation: countdown-pop 0.9s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
}

@keyframes countdown-pop {
    0% {
        transform: scale(0.2);
        opacity: 0;
    }
    40% {
        transform: scale(1.2);
        opacity: 1;
    }
    70% {
        transform: scale(1);
        opacity: 1;
    }
    100% {
        transform: scale(1.5);
        opacity: 0;
    }
}
</style>
