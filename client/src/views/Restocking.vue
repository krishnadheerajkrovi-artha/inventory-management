<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="budget-row">
          <label class="budget-label" for="budget-slider">{{ t('restocking.budget') }}</label>
          <span class="budget-readout">{{ money(budget) }}</span>
        </div>
        <input
          id="budget-slider"
          v-model.number="budget"
          type="range"
          class="budget-slider"
          min="0"
          :max="maxBudget"
          :step="BUDGET_STEP"
          :aria-label="t('restocking.budgetAria')"
        />
        <div class="budget-scale">
          <span>{{ money(0) }}</span>
          <span>{{ money(maxBudget) }}</span>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value">{{ money(budget) }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.plannedSpend') }}</div>
          <div class="stat-value">{{ money(plannedSpend) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.remaining') }}</div>
          <div class="stat-value">{{ money(remaining) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.longestLeadTime') }}</div>
          <div class="stat-value">{{ t('restocking.days', { count: longestLeadTime }) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header header-with-action">
          <h3 class="card-title">{{ t('restocking.recommendedItems') }} ({{ recommendations.length }})</h3>
          <button
            type="button"
            class="place-order-btn"
            :disabled="recommendations.length === 0 || submitting"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="submitError" class="error" role="alert">{{ submitError }}</div>
        <div v-if="placedOrder" class="success-banner" role="status">
          <span>{{ t('restocking.orderPlaced', { orderNumber: placedOrder.order_number }) }}</span>
          <router-link to="/orders" class="banner-link">{{ t('restocking.viewOrders') }}</router-link>
        </div>

        <div v-if="recommendations.length === 0" class="empty-state">
          {{ hasGrowthItems ? t('restocking.emptyState') : t('restocking.noGrowth') }}
        </div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.item') }}</th>
                <th>{{ t('restocking.table.sku') }}</th>
                <th class="num">{{ t('restocking.table.quantity') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineCost') }}</th>
                <th class="num">{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="rec in recommendations" :key="rec.item_sku">
                <td><strong>{{ translateProductName(rec.item_name) }}</strong></td>
                <td>{{ rec.item_sku }}</td>
                <td class="num">{{ rec.quantity }}</td>
                <td class="num">{{ money(rec.unit_cost) }}</td>
                <td class="num"><strong>{{ money(rec.line_cost) }}</strong></td>
                <td class="num">{{ t('restocking.days', { count: rec.lead_time_days }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'

const BUDGET_STEP = 50

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, translateProductName } = useI18n()

    const currencySymbol = computed(() => {
      return currentCurrency.value === 'JPY' ? '¥' : '$'
    })

    // Always show two decimals for money so values like 42.5 read as 42.50
    const money = (value) => currencySymbol.value + Number(value).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })

    const loading = ref(true)
    const error = ref(null)
    const forecasts = ref([])
    const budget = ref(0)
    const submitting = ref(false)
    const submitError = ref(null)
    const placedOrder = ref(null)

    // Only items whose demand is forecast to grow need restocking
    const growthItems = computed(() => {
      return forecasts.value.filter(f => f.forecasted_demand > f.current_demand)
    })
    const hasGrowthItems = computed(() => growthItems.value.length > 0)

    // Cost to cover every unit of growth, rounded up to the slider step so the max is reachable
    const maxBudget = computed(() => {
      const total = growthItems.value.reduce(
        (sum, f) => sum + (f.forecasted_demand - f.current_demand) * f.unit_cost, 0
      )
      return Math.ceil(total / BUDGET_STEP) * BUDGET_STEP
    })

    const recommendations = computed(() => {
      // Largest growth first, so the budget goes to the biggest gaps
      const sorted = [...growthItems.value].sort((a, b) =>
        (b.forecasted_demand - b.current_demand) - (a.forecasted_demand - a.current_demand)
      )

      // Greedy fill: take as many units as the growth needs or the remaining budget
      // allows (whole units only), then move on. Items we cannot afford even one unit of are skipped.
      let remainingBudget = budget.value
      const result = []
      for (const f of sorted) {
        if (!(f.unit_cost > 0)) continue
        const growth = f.forecasted_demand - f.current_demand
        const quantity = Math.min(growth, Math.floor(remainingBudget / f.unit_cost))
        if (quantity < 1) continue
        const lineCost = Math.round(quantity * f.unit_cost * 100) / 100
        remainingBudget -= quantity * f.unit_cost
        result.push({
          item_sku: f.item_sku,
          item_name: f.item_name,
          quantity,
          unit_cost: f.unit_cost,
          line_cost: lineCost,
          lead_time_days: f.lead_time_days
        })
      }
      return result
    })

    const plannedSpend = computed(() => {
      const total = recommendations.value.reduce((sum, r) => sum + r.line_cost, 0)
      return Math.round(total * 100) / 100
    })
    const remaining = computed(() => Math.round((budget.value - plannedSpend.value) * 100) / 100)
    const longestLeadTime = computed(() => {
      return recommendations.value.reduce((max, r) => Math.max(max, r.lead_time_days), 0)
    })

    const loadForecasts = async () => {
      try {
        loading.value = true
        error.value = null
        forecasts.value = await api.getDemandForecasts()
        // Start at roughly half of the full-coverage cost, on a step boundary
        budget.value = Math.floor(maxBudget.value / 2 / BUDGET_STEP) * BUDGET_STEP
      } catch (err) {
        console.error(err)
        error.value = t('restocking.loadError') + ': ' + err.message
      } finally {
        loading.value = false
      }
    }

    // FastAPI returns detail as a string for 400s and as a list of objects for 422s
    const extractDetail = (err) => {
      const detail = err.response?.data?.detail
      if (typeof detail === 'string') return detail
      if (Array.isArray(detail)) return detail.map(d => d.msg).join('; ')
      return err.message
    }

    const placeOrder = async () => {
      if (submitting.value || recommendations.value.length === 0) return
      submitting.value = true
      submitError.value = null
      placedOrder.value = null
      try {
        placedOrder.value = await api.createRestockingOrder({
          items: recommendations.value.map(r => ({ item_sku: r.item_sku, quantity: r.quantity })),
          budget: budget.value
        })
      } catch (err) {
        console.error(err)
        submitError.value = t('restocking.orderFailed') + ': ' + extractDetail(err)
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadForecasts)

    return {
      t,
      BUDGET_STEP,
      loading,
      error,
      budget,
      maxBudget,
      recommendations,
      hasGrowthItems,
      plannedSpend,
      remaining,
      longestLeadTime,
      submitting,
      submitError,
      placedOrder,
      money,
      translateProductName,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-card {
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.25rem;
}

.budget-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 0.75rem;
}

.budget-label {
  font-size: 0.813rem;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.budget-readout {
  font-size: 1.5rem;
  font-weight: 700;
  color: #0f172a;
}

/* Matches FilterBar .filter-select look and focus ring */
.budget-slider {
  width: 100%;
  padding: 0.4rem 0.75rem;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  background: white;
  cursor: pointer;
  accent-color: #3b82f6;
  transition: all 0.2s;
}

.budget-slider:hover {
  border-color: #94a3b8;
}

.budget-slider:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.budget-scale {
  display: flex;
  justify-content: space-between;
  margin-top: 0.375rem;
  font-size: 0.813rem;
  color: #64748b;
}

.header-with-action {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

/* Primary button, same look as .task-add-btn in TasksModal */
.place-order-btn {
  padding: 0.75rem 1.75rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s ease, opacity 0.2s ease;
  white-space: nowrap;
  height: fit-content;
}

.place-order-btn:hover:not(:disabled) {
  transform: translateY(-2px);
}

.place-order-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.success-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  color: #166534;
  padding: 1rem;
  border-radius: 8px;
  margin: 1rem 0;
  font-size: 0.938rem;
}

.banner-link {
  color: #166534;
  font-weight: 600;
  text-decoration: underline;
}

.empty-state {
  padding: 2rem;
  text-align: center;
  color: #64748b;
  font-size: 0.938rem;
}

.num {
  text-align: right;
}
</style>
