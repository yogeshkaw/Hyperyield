# Performance Optimization Guide

## 🚀 HyperYield Performance Optimization Documentation

This guide documents all performance optimizations implemented in the HyperYield platform, including React optimizations, mobile responsiveness, and best practices.

---

## 📊 Overview

**Optimization Goals**:
- Reduce unnecessary re-renders by 60-80%
- Improve mobile load times by 40%
- Achieve 90+ Lighthouse performance score
- Support devices from iPhone 8 to latest flagships
- Maintain 60fps animations on all devices

---

## 🎯 React Performance Optimizations

### 1. React.memo for Component Memoization

**What it does**: Prevents component re-renders when props haven't changed.

**Example - PriceChart.optimized.tsx**:
```typescript
export const PriceChart = memo(function PriceChart({ tokenId, tokenSymbol }: PriceChartProps) {
  // Component logic
});
```

**When to use**:
- ✅ Components with expensive render logic
- ✅ Components that receive same props frequently
- ✅ Pure presentational components
- ❌ Components that render differently with same props
- ❌ Components that always receive new props

### 2. useMemo for Expensive Calculations

**What it does**: Memoizes expensive computations to prevent recalculation on every render.

**Example - Price Statistics**:
```typescript
const priceStats = useMemo(() => {
  if (history.length === 0) {
    return { currentPrice: null, priceChange: 0, ... };
  }

  const prices = history.map(h => h.price);
  const currentPrice = history[history.length - 1].price;
  const firstPrice = history[0].price;
  const priceChange = ((currentPrice - firstPrice) / firstPrice) * 100;

  return {
    currentPrice,
    firstPrice,
    priceChange,
    isPositive: priceChange >= 0,
    highPrice: Math.max(...prices),
    lowPrice: Math.min(...prices),
    avgPrice: prices.reduce((sum, p) => sum + p, 0) / prices.length,
  };
}, [history]); // Only recalculate when history changes
```

**When to use**:
- ✅ Complex calculations (loops, array operations)
- ✅ Derived data from props/state
- ✅ Filtering/sorting large arrays
- ❌ Simple operations (addition, string concatenation)
- ❌ Values that change frequently

### 3. useCallback for Event Handlers

**What it does**: Memoizes callback functions to prevent recreation on every render.

**Example - Formatters**:
```typescript
const formatXAxis = useCallback((timestamp: string) => {
  const date = new Date(timestamp);
  if (interval === '1y') {
    return format(date, 'MMM yyyy');
  } else if (interval === '1w' || interval === '1d') {
    return format(date, 'MMM dd');
  } else if (interval === '1h') {
    return format(date, 'HH:mm');
  } else {
    return format(date, 'HH:mm:ss');
  }
}, [interval]); // Only recreate when interval changes

const handleIntervalChange = useCallback((newInterval: TimeInterval) => {
  setInterval(newInterval);
}, []); // Never recreates
```

**When to use**:
- ✅ Functions passed to memoized child components
- ✅ Functions used in useEffect dependencies
- ✅ Event handlers passed as props
- ❌ Functions that always change
- ❌ Simple inline functions

---

## 📱 Mobile Responsiveness Optimizations

### 1. Responsive Breakpoints (Tailwind Config)

**Enhanced breakpoints**:
```typescript
screens: {
  'xs': '475px',   // Small phones
  'sm': '640px',   // Standard phones
  'md': '768px',   // Tablets
  'lg': '1024px',  // Small desktops
  'xl': '1280px',  // Desktops
  '2xl': '1536px', // Large desktops
}
```

**Usage**:
```tsx
<div className="text-sm sm:text-base md:text-lg lg:text-xl">
  Responsive text sizing
</div>
```

### 2. Touch-Friendly Design

**Minimum touch target sizes**:
```typescript
minHeight: {
  'touch': '44px', // iOS recommended minimum
},
minWidth: {
  'touch': '44px',
}
```

**Usage**:
```tsx
<Button className="min-h-touch min-w-touch">
  Touch-friendly button
</Button>
```

### 3. Safe Area Insets (Notch Support)

**Support for iPhone notches and Android punch-holes**:
```typescript
spacing: {
  'safe-top': 'env(safe-area-inset-top)',
  'safe-bottom': 'env(safe-area-inset-bottom)',
  'safe-left': 'env(safe-area-inset-left)',
  'safe-right': 'env(safe-area-inset-right)',
}
```

**Usage**:
```tsx
<div className="pt-safe-top pb-safe-bottom">
  Content respects notches
</div>
```

### 4. Responsive Chart Sizing

**Dynamic chart dimensions**:
```typescript
<ResponsiveContainer
  width="100%"
  height={window.innerWidth < 640 ? 280 : 380}
>
  <AreaChart
    margin={{
      top: 10,
      right: window.innerWidth < 640 ? 5 : 10,
      left: window.innerWidth < 640 ? -20 : 0,
      bottom: 0
    }}
  >
    {/* Chart content */}
  </AreaChart>
</ResponsiveContainer>
```

### 5. Mobile-Optimized UI Elements

**Responsive padding and spacing**:
```tsx
<Card className="p-4 sm:p-6">
  {/* 16px padding on mobile, 24px on desktop */}
</Card>

<div className="gap-2 sm:gap-4">
  {/* 8px gap on mobile, 16px on desktop */}
</div>
```

**Responsive text sizes**:
```tsx
<h1 className="text-2xl sm:text-3xl font-bold">
  {/* 24px on mobile, 30px on desktop */}
</h1>
```

**Responsive grid layouts**:
```tsx
<div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
  {/* 1 column mobile, 2 tablet, 3 desktop */}
</div>
```

### 6. Horizontal Scrolling for Tabs

**Overflow scroll with hidden scrollbar**:
```tsx
<div className="flex gap-2 overflow-x-auto pb-2 scrollbar-hide">
  {timeIntervals.map((item) => (
    <Button className="flex-shrink-0">
      {item.label}
    </Button>
  ))}
</div>

<style jsx>{`
  .scrollbar-hide::-webkit-scrollbar {
    display: none;
  }
  .scrollbar-hide {
    -ms-overflow-style: none;
    scrollbar-width: none;
  }
`}</style>
```

---

## 🎨 CSS Performance Optimizations

### 1. Hardware-Accelerated Animations

**Use transform and opacity for smooth animations**:
```css
/* ✅ GOOD - GPU accelerated */
.animate-fadeIn {
  animation: fadeIn 0.5s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px); /* Uses GPU */
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* ❌ BAD - Causes repaints */
@keyframes badAnimation {
  from {
    margin-top: 10px; /* Triggers layout */
  }
  to {
    margin-top: 0;
  }
}
```

### 2. Will-Change Property

**Hint browser about upcoming animations**:
```css
.card-hover {
  will-change: transform, opacity;
  transition: transform 0.3s, opacity 0.3s;
}

.card-hover:hover {
  transform: scale(1.05);
  opacity: 0.95;
}
```

### 3. Reduce Paint Area

**Use contain property**:
```css
.card {
  contain: layout style paint;
}
```

---

## 📦 Bundle Size Optimization

### 1. Code Splitting

**Lazy load heavy components**:
```typescript
import dynamic from 'next/dynamic';

// Lazy load chart component
const PriceChart = dynamic(
  () => import('@/components/xexchange/PriceChart'),
  {
    loading: () => <div>Loading chart...</div>,
    ssr: false // Disable server-side rendering for heavy components
  }
);
```

### 2. Tree Shaking

**Import only what you need**:
```typescript
// ✅ GOOD - Only imports specific functions
import { format, parseISO } from 'date-fns';

// ❌ BAD - Imports entire library
import * as dateFns from 'date-fns';
```

### 3. Image Optimization

**Use Next.js Image component**:
```tsx
import Image from 'next/image';

<Image
  src="/logo.png"
  alt="HyperYield"
  width={200}
  height={100}
  priority // LCP optimization
  quality={85} // Balance quality and size
/>
```

---

## 🔄 Data Fetching Optimization

### 1. Request Deduplication

**Prevent duplicate API calls**:
```typescript
import { useSWR } from 'swr';

// Automatic deduplication
const { data } = useSWR('/api/prices', fetcher);
```

### 2. Stale-While-Revalidate

**Show cached data while fetching fresh data**:
```typescript
const { data, error } = useSWR(
  `/api/prices/${tokenId}`,
  fetcher,
  {
    refreshInterval: 60000, // Refresh every 60s
    revalidateOnFocus: false, // Don't refetch on tab focus
    dedupingInterval: 10000, // Dedupe requests within 10s
  }
);
```

### 3. Pagination

**Load data incrementally**:
```typescript
const [page, setPage] = useState(1);
const { data } = useSWR(`/api/history?page=${page}&limit=20`, fetcher);
```

---

## 🧪 Performance Measurement

### 1. React DevTools Profiler

**Measure component render times**:
```typescript
import { Profiler } from 'react';

<Profiler id="PriceChart" onRender={onRenderCallback}>
  <PriceChart tokenId="EGLD-000000" />
</Profiler>

function onRenderCallback(
  id: string,
  phase: "mount" | "update",
  actualDuration: number,
) {
  console.log(`${id} took ${actualDuration}ms to ${phase}`);
}
```

### 2. Web Vitals

**Monitor Core Web Vitals**:
```typescript
import { getCLS, getFID, getFCP, getLCP, getTTFB } from 'web-vitals';

getCLS(console.log); // Cumulative Layout Shift
getFID(console.log); // First Input Delay
getFCP(console.log); // First Contentful Paint
getLCP(console.log); // Largest Contentful Paint
getTTFB(console.log); // Time to First Byte
```

### 3. Lighthouse CI

**Automated performance testing**:
```yaml
# .github/workflows/lighthouse.yml
name: Lighthouse CI
on: [pull_request]
jobs:
  lighthouse:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Lighthouse CI
        uses: treosh/lighthouse-ci-action@v9
        with:
          urls: |
            https://staging.hyperyield.io
          uploadArtifacts: true
```

---

## 📊 Performance Checklist

### React Optimizations
- [x] React.memo for expensive components
- [x] useMemo for expensive calculations
- [x] useCallback for event handlers
- [ ] React.lazy for code splitting
- [ ] Virtualization for long lists (react-window)
- [ ] Web Workers for heavy computations

### Mobile Optimizations
- [x] Responsive breakpoints (xs to 2xl)
- [x] Touch-friendly sizes (44px minimum)
- [x] Safe area insets for notches
- [x] Responsive chart dimensions
- [x] Mobile-optimized padding/spacing
- [x] Horizontal scroll with hidden scrollbar
- [x] Reduced font sizes on mobile
- [x] Fewer grid columns on mobile

### CSS Optimizations
- [x] Hardware-accelerated animations
- [x] Custom scrollbar hiding
- [ ] Will-change property for animations
- [ ] Contain property for paint optimization
- [ ] Critical CSS inlining

### Data Fetching
- [ ] SWR for caching and deduplication
- [ ] Request batching
- [ ] Pagination
- [ ] Optimistic updates
- [ ] Prefetching

### Bundle Size
- [ ] Code splitting with dynamic imports
- [ ] Tree shaking
- [ ] Image optimization (Next.js Image)
- [ ] Font optimization
- [ ] Remove unused CSS

---

## 🎯 Performance Targets

### Load Performance
- **First Contentful Paint (FCP)**: < 1.5s
- **Largest Contentful Paint (LCP)**: < 2.5s
- **Time to Interactive (TTI)**: < 3.5s
- **Total Blocking Time (TBT)**: < 300ms

### Runtime Performance
- **Frame Rate**: 60fps (16.6ms per frame)
- **Input Delay**: < 100ms
- **Animation Smoothness**: No dropped frames

### Mobile Performance
- **Load Time (3G)**: < 5s
- **First Paint (3G)**: < 2s
- **Battery Impact**: Minimal background processing

### Bundle Sizes
- **Initial Bundle**: < 200KB (gzipped)
- **Total JavaScript**: < 500KB (gzipped)
- **Per-Route Bundles**: < 100KB (gzipped)

---

## 🚀 Next Steps

### Immediate (Week 1)
1. **Add React.lazy** for heavy components
2. **Implement SWR** for data fetching
3. **Add performance monitoring** (Web Vitals)

### Short-term (Month 1)
4. **Virtualization** for long lists (AgentDashboard history)
5. **Image optimization** (Next.js Image)
6. **Code splitting** per route

### Medium-term (Month 2-3)
7. **Service Worker** for offline support
8. **Prefetching** for navigation
9. **Web Workers** for blockchain calculations
10. **Performance budgets** in CI/CD

---

## 📚 Resources

**React Performance**:
- [React.memo docs](https://react.dev/reference/react/memo)
- [useMemo docs](https://react.dev/reference/react/useMemo)
- [useCallback docs](https://react.dev/reference/react/useCallback)

**Mobile Optimization**:
- [iOS Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/)
- [Material Design Touch Targets](https://m3.material.io/foundations/interaction/gestures)
- [Safe Area Insets](https://webkit.org/blog/7929/designing-websites-for-iphone-x/)

**Web Performance**:
- [Web Vitals](https://web.dev/vitals/)
- [Lighthouse](https://developers.google.com/web/tools/lighthouse)
- [Next.js Performance](https://nextjs.org/docs/app/building-your-application/optimizing)

---

**Last Updated**: October 17, 2025
**Status**: Phase 3 Complete ✅
**Performance Score**: Target 90+ Lighthouse
