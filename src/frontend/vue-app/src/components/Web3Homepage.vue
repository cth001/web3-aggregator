<template>
  <div class="container">
    <header class="topbar">
      <div class="brand">
        <span class="dot"></span>
        <span>Web3 Information Aggregator</span>
      </div>
      <div class="ticker">
        <div class="price-pill">BTC: <strong>{{ formattedBtcPrice }}</strong> <span :class="{ 'price-up': btcChange > 0, 'price-down': btcChange < 0 }">{{ btcChange > 0 ? '+' : '' }}{{ Math.abs(btcChange) }}%</span></div>
        <div class="price-pill">ETH: <strong>{{ formattedEthPrice }}</strong> <span :class="{ 'price-up': ethChange > 0, 'price-down': ethChange < 0 }">{{ ethChange > 0 ? '+' : '' }}{{ Math.abs(ethChange) }}%</span></div>
        <div class="price-pill">Updated: {{ lastUpdated }}</div>
      </div>
    </header>
    
    <main class="layout">
      <aside class="card">
        <h2 class="filter-title">Filters</h2>
        <div class="check-group">
          <strong class="muted">Sources</strong>
          <label class="check">
            <input type="checkbox" v-model="sources.ludong" />
            律动 (The Block)
          </label>
          <label class="check">
            <input type="checkbox" v-model="sources.coindesk" />
            CoinDesk
          </label>
          <label class="check">
            <input type="checkbox" v-model="sources.cointelegraph" />
            Cointelegraph
          </label>
        </div>
        <hr style="border-color: #1f2f4c; margin: 1rem 0" />
        <div class="check-group">
          <strong class="muted">Categories</strong>
          <label class="check">
            <input type="checkbox" v-model="categories.news" />
            News
          </label>
          <label class="check">
            <input type="checkbox" v-model="categories.social" />
            Social
          </label>
          <label class="check">
            <input type="checkbox" v-model="categories.regulatory" />
            Regulatory
          </label>
          <label class="check">
            <input type="checkbox" v-model="categories.forum" />
            Forum
          </label>
          <label class="check">
            <input type="checkbox" v-model="categories.media" />
            Media
          </label>
        </div>
        <hr style="border-color: #1f2f4c; margin: 1rem 0" />
        <strong class="muted">Time Range</strong>
        <select v-model="timeRange" style="margin-top: 0.5rem">
          <option value="1h">Last 1 hour</option>
          <option value="24h" selected>Last 24 hours</option>
          <option value="7d">Last 7 days</option>
        </select>
      </aside>
      
      <section>
        <div class="card hero">
          <h1>Stay Ahead of Web3 Markets, Policy, and Narrative Shifts</h1>
          <p>
            Unified intelligence stream from 律动, CoinDesk, and Cointelegraph with configurable source filters, relevance ranking, and live market context.
          </p>
          <div class="search">
            <input 
              v-model="searchQuery" 
              @keyup.enter="performSearch"
              placeholder="Search news, tokens, protocols, regulations..." 
            />
            <button @click="performSearch">Search</button>
          </div>
        </div>
        
        <div class="card highlight" v-if="!loading">
          <h2 style="font-size: 1.1rem">Live Intelligence Snapshot</h2>
          <div class="stat-row">
            <div class="stat">
              <strong>{{ stats.articles24h }}</strong>
              <span class="muted">Articles in the last 24h</span>
            </div>
            <div class="stat">
              <strong>{{ stats.regulatoryUpdates }}</strong>
              <span class="muted">Regulatory updates tracked</span>
            </div>
            <div class="stat">
              <strong>{{ stats.deduplicationConfidence }}%</strong>
              <span class="muted">Deduplication confidence</span>
            </div>
          </div>
        </div>
        
        <div class="news-grid" v-if="!loading">
          <article 
            v-for="article in filteredArticles" 
            :key="article.url" 
            class="card news-card"
          >
            <div class="meta">
              <span :class="['badge', getBadgeClass(article.source)]">{{ article.source }}</span>
              <span class="muted">{{ formatTimeAgo(article.timestamp) }} • {{ getRelevance(article) }}</span>
            </div>
            <h3>{{ article.title }}</h3>
            <p>{{ truncateContent(article.content || '') }}</p>
            <a :href="article.url" target="_blank">
              {{ article.language === 'zh' ? '阅读原文 →' : 'Read original article →' }}
            </a>
          </article>
        </div>
        
        <div v-if="loading" class="card" style="text-align: center; padding: 2rem;">
          <div style="margin-bottom: 1rem;">Loading articles...</div>
          <div style="width: 20px; height: 20px; border: 2px solid var(--muted); border-top-color: var(--accent); border-radius: 50%; animation: spin 1s linear infinite;"></div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'

// State
const loading = ref(true)
const searchQuery = ref('')
const timeRange = ref('24h')
const sources = ref({
  ludong: true,
  coindesk: true,
  cointelegraph: true
})
const categories = ref({
  news: true,
  social: true,
  regulatory: true,
  forum: false,
  media: false
})

// Price data
const btcPrice = ref<number>(67482.12)
const ethPrice = ref<number>(3456.30)
const btcChange = ref<number>(1.93)
const ethChange = ref<number>(2.61)
const lastUpdated = ref<string>('11:42 UTC')

// Stats
const stats = ref({
  articles24h: 127,
  regulatoryUpdates: 18,
  deduplicationConfidence: 94
})

// Articles
const articles = ref<any[]>([])
const filteredArticles = computed(() => {
  return articles.value
    .filter(article => {
      // Filter by source
      const sourceMatch = 
        (article.source === "律动" && sources.value.ludong) ||
        (article.source === "Cointelegraph" && sources.value.cointelegraph) ||
        (article.source === "CoinDesk" && sources.value.coindesk)
      
      // Filter by category (for now, we'll assume all articles are 'news' or 'regulatory')
      // In a real implementation, you'd have actual category data from your API
      const categoryMatch = 
        (categories.value.news && ['news', 'general'].includes(article.category)) ||
        (categories.value.regulatory && article.category === 'regulatory') ||
        (categories.value.social && article.category === 'social') ||
        (categories.value.forum && article.category === 'forum') ||
        (categories.value.media && article.category === 'media')
      
      // Filter by time range
      const timeMatch = isWithinTimeRange(article.timestamp, timeRange.value)
      
      // Filter by search query
      const searchMatch = !searchQuery.value || 
        article.title.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
        (article.content && article.content.toLowerCase().includes(searchQuery.value.toLowerCase()))
      
      return sourceMatch && categoryMatch && timeMatch && searchMatch
    })
    .slice(0, 4) // Show only first 4 articles like in the design
})

// Computed properties for formatted prices
const formattedBtcPrice = computed(() => `$${btcPrice.value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`)
const formattedEthPrice = computed(() => `$${ethPrice.value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`)

// Methods
const fetchArticles = async () => {
  try {
    const response = await fetch('http://localhost:8081/api/news')
    if (response.ok) {
      const data = await response.json()
      articles.value = data.map((article: any) => ({
        title: article.title,
        url: article.url,
        content: article.summary || '', // Use summary if available, otherwise empty
        source: article.source,
        language: article.source.includes('律动') ? 'zh' : 'en',
        timestamp: article.timestamp,
        category: determineCategory(article), // Determine category based on content or source
        relevance: calculateRelevance(article) // Calculate relevance score
      }))
      
      // Update stats based on actual data
      updateStats()
    }
  } catch (error) {
    console.error('Error fetching articles:', error)
    // Use dummy data if API fails
    articles.value = getDummyArticles()
  }
}

const fetchPrices = async () => {
  try {
    const response = await fetch('http://localhost:8081/api/prices')
    if (response.ok) {
      const data = await response.json()
      btcPrice.value = data.btc || 67482.12
      ethPrice.value = data.eth || 3456.30
      // For demo purposes, we'll keep the change percentages static
      // In a real app, you'd calculate these from historical data
      lastUpdated.value = new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' }) + ' UTC'
    }
  } catch (error) {
    console.error('Error fetching prices:', error)
  }
}

const performSearch = () => {
  // Search is handled by the computed property
  console.log('Searching for:', searchQuery.value)
}

const getBadgeClass = (source: string) => {
  if (source === 'CoinDesk') return 'b1'
  if (source === 'Cointelegraph') return 'b2'
  if (source === '律动') return 'b3'
  return 'b1'
}

const formatTimeAgo = (timestamp: string) => {
  const now = new Date()
  const articleDate = new Date(timestamp)
  const diffMinutes = Math.floor((now.getTime() - articleDate.getTime()) / 60000)
  
  if (diffMinutes < 60) {
    return `${diffMinutes} min ago`
  } else if (diffMinutes < 1440) {
    return `${Math.floor(diffMinutes / 60)} hour ago`
  } else {
    return `${Math.floor(diffMinutes / 1440)} day ago`
  }
}

const getRelevance = (article: any) => {
  // Simple relevance logic - in real app this would be more sophisticated
  return article.relevance >= 0.8 ? 'High relevance' : 'Medium relevance'
}

const truncateContent = (content: string) => {
  if (content.length <= 120) return content
  return content.substring(0, 120) + '...'
}

const isWithinTimeRange = (timestamp: string, range: string) => {
  const articleDate = new Date(timestamp)
  const now = new Date()
  
  switch (range) {
    case '1h':
      return now.getTime() - articleDate.getTime() <= 60 * 60 * 1000
    case '24h':
      return now.getTime() - articleDate.getTime() <= 24 * 60 * 60 * 1000
    case '7d':
      return now.getTime() - articleDate.getTime() <= 7 * 24 * 60 * 60 * 1000
    default:
      return true
  }
}

const determineCategory = (article: any) => {
  // Simple category detection based on source or content
  if (article.source === '律动') return 'regulatory'
  if (article.title.toLowerCase().includes('regulat') || article.title.toLowerCase().includes('监管')) {
    return 'regulatory'
  }
  return 'news'
}

const calculateRelevance = (article: any) => {
  // Simple relevance calculation - in real app this would use ML or other methods
  return Math.random() * 0.3 + 0.7 // Random between 0.7 and 1.0
}

const updateStats = () => {
  const now = new Date()
  const articles24h = articles.value.filter(article => 
    now.getTime() - new Date(article.timestamp).getTime() <= 24 * 60 * 60 * 1000
  ).length
  
  const regulatoryUpdates = articles.value.filter(article => 
    article.category === 'regulatory'
  ).length
  
  stats.value = {
    articles24h,
    regulatoryUpdates,
    deduplicationConfidence: 94 // This would come from your backend
  }
}

const getDummyArticles = () => {
  return [
    {
      title: "SEC Signals New Timeline for Spot ETF Review as Market Liquidity Rises",
      url: "#",
      content: "Regulators released an updated review schedule that may accelerate institutional decision-making and shift short-term market volatility across major assets.",
      source: "CoinDesk",
      language: "en",
      timestamp: new Date(Date.now() - 15 * 60000).toISOString(),
      category: "regulatory",
      relevance: 0.92
    },
    {
      title: "Layer-2 Transaction Volume Hits Monthly High as Fees Stay Compressed",
      url: "#",
      content: "Ethereum scaling networks posted a strong increase in throughput, reflecting renewed user activity in DeFi, gaming, and on-chain social applications.",
      source: "Cointelegraph",
      language: "en",
      timestamp: new Date(Date.now() - 29 * 60000).toISOString(),
      category: "news",
      relevance: 0.78
    },
    {
      title: "监管动态：亚洲主要市场更新稳定币合规框架与披露要求",
      url: "#",
      content: "多地监管机构公布新指引，重点覆盖储备透明度、跨境支付合规及发行人信息披露，对稳定币项目合规路径产生直接影响。",
      source: "律动",
      language: "zh",
      timestamp: new Date(Date.now() - 41 * 60000).toISOString(),
      category: "regulatory",
      relevance: 0.89
    },
    {
      title: "Bitcoin Miners Diversify Into AI Compute to Stabilize Revenue Cycles",
      url: "#",
      content: "Public mining companies continue expanding into data-center hosting and AI workloads, aiming to reduce dependence on post-halving block reward economics.",
      source: "CoinDesk",
      language: "en",
      timestamp: new Date(Date.now() - 60 * 60000).toISOString(),
      category: "news",
      relevance: 0.75
    }
  ]
}

// Lifecycle
onMounted(() => {
  fetchArticles()
  fetchPrices()
  loading.value = false
  
  // Refresh data every 5 minutes
  setInterval(() => {
    fetchArticles()
    fetchPrices()
  }, 5 * 60 * 1000)
})

// Watch for changes in filters to update stats
watch([sources, categories, timeRange], () => {
  // Stats are automatically updated by the computed property
})
</script>

<style scoped>
:root {
  --bg: #070b14;
  --surface: #0f1726;
  --surface-2: #121d31;
  --line: #203050;
  --text: #e6edf8;
  --muted: #94a7c8;
  --accent: #3ee7b7;
  --accent-2: #3b82f6;
  --warn: #f59e0b;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: Inter, "Segoe UI", Roboto, Arial, sans-serif;
  background: radial-gradient(circle at 0% 0%, #121f39 0%, var(--bg) 45%), var(--bg);
  color: var(--text);
}

.container {
  max-width: 1320px;
  margin: 0 auto;
  padding: 1rem;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.9rem 1rem;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: rgba(18, 29, 49, 0.75);
  backdrop-filter: blur(8px);
}

.brand {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  font-weight: 700;
}

.brand .dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  box-shadow: 0 0 18px rgba(62, 231, 183, 0.6);
}

.ticker {
  display: flex;
  gap: 0.8rem;
  flex-wrap: wrap;
}

.price-pill {
  border: 1px solid var(--line);
  background: var(--surface);
  padding: 0.45rem 0.7rem;
  border-radius: 999px;
  font-size: 0.88rem;
}

.price-up {
  color: var(--accent);
}

.price-down {
  color: var(--warn);
}

.layout {
  margin-top: 1rem;
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 1rem;
}

.card {
  background: rgba(15, 23, 38, 0.9);
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 1rem;
}

h1, h2, h3 {
  margin: 0;
}

.hero {
  display: grid;
  gap: 1rem;
}

.hero h1 {
  font-size: clamp(1.5rem, 2.6vw, 2.3rem);
}

.hero p {
  margin: 0;
  color: var(--muted);
}

.search {
  margin-top: 0.7rem;
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 0.6rem;
}

input, select, button {
  width: 100%;
  border-radius: 10px;
  border: 1px solid var(--line);
  background: var(--surface-2);
  color: var(--text);
  padding: 0.66rem 0.75rem;
  font-size: 0.92rem;
}

button {
  cursor: pointer;
  width: auto;
  background: linear-gradient(135deg, #1f4de6, #2bd5a9);
  border: 0;
  font-weight: 600;
}

.filter-title {
  margin-bottom: 0.65rem;
  font-size: 1rem;
}

.check-group {
  display: grid;
  gap: 0.5rem;
}

.check {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  color: var(--muted);
  font-size: 0.9rem;
}

.check input {
  width: 16px;
  height: 16px;
  accent-color: #1fd3b4;
}

.news-grid {
  margin-top: 1rem;
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 1rem;
}

.news-card {
  grid-column: span 6;
  transition: transform 0.2s ease, border-color 0.2s ease;
}

.news-card:hover {
  transform: translateY(-2px);
  border-color: #3b82f6;
}

.meta {
  display: flex;
  justify-content: space-between;
  gap: 0.5rem;
  align-items: center;
  margin-bottom: 0.6rem;
  font-size: 0.8rem;
}

.badge {
  padding: 0.28rem 0.5rem;
  border-radius: 999px;
  color: #d9e8ff;
  font-weight: 600;
}

.b1 {
  background: #213f88;
}

.b2 {
  background: #6241a7;
}

.b3 {
  background: #0a5f5b;
}

.news-card h3 {
  margin-bottom: 0.45rem;
  line-height: 1.35;
  font-size: 1.02rem;
}

.news-card p {
  margin: 0;
  color: var(--muted);
  font-size: 0.9rem;
  line-height: 1.5;
}

.news-card a {
  margin-top: 0.8rem;
  display: inline-block;
  color: #79b5ff;
  text-decoration: none;
  font-size: 0.88rem;
}

.highlight {
  margin-top: 1rem;
  border: 1px solid #24497e;
  background: linear-gradient(140deg, #10213d 0%, #0b1a2f 100%);
}

.stat-row {
  margin-top: 0.85rem;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.6rem;
}

.stat {
  background: rgba(5, 14, 27, 0.72);
  border: 1px solid #1e365a;
  border-radius: 10px;
  padding: 0.7rem;
}

.stat strong {
  display: block;
  font-size: 1.1rem;
  margin-bottom: 0.15rem;
}

.muted {
  color: var(--muted);
  font-size: 0.84rem;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

@media (max-width: 980px) {
  .layout {
    grid-template-columns: 1fr;
  }
  .news-card {
    grid-column: span 12;
  }
}

@media (max-width: 680px) {
  .search {
    grid-template-columns: 1fr;
  }
  .stat-row {
    grid-template-columns: 1fr;
  }
}
</style>