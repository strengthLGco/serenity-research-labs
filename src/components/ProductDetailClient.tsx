'use client'

import Image from 'next/image'
import { useState } from 'react'
import { useCart } from '@/context/CartContext'
import LifecycleSignupForm from '@/components/LifecycleSignupForm'
import type { Product } from '@/types'

const TABS = ['Research', 'Specifications', 'COA'] as const
type Tab = (typeof TABS)[number]

interface ProductDetailClientProps {
  product: Product
}

export default function ProductDetailClient({ product }: ProductDetailClientProps) {
  const { addItem } = useCart()
  const [quantity, setQuantity] = useState(1)
  const [activeTab, setActiveTab] = useState<Tab>('Research')
  const [added, setAdded] = useState(false)

  function decrement() {
    setQuantity((q) => Math.max(1, q - 1))
  }

  function increment() {
    setQuantity((q) => Math.min(99, q + 1))
  }

  function handleAdd() {
    addItem(product, quantity)
    setAdded(true)
    setTimeout(() => setAdded(false), 2000)
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-[55%_45%] min-h-[60vh]">
      <div className="bg-gradient-to-br from-slate-50 to-blue-50 flex items-center justify-center aspect-square lg:aspect-auto lg:min-h-[480px] overflow-hidden">
        <Image
          src={product.image}
          alt={`${product.name} research product packaging`}
          width={1200}
          height={1200}
          priority
          className="h-full w-full object-contain p-6 lg:p-10"
        />
      </div>

      <div className="p-10 lg:p-16 flex flex-col justify-center">
        <p className="text-xs font-medium tracking-[0.2em] uppercase text-blue-600 mb-3">{product.category}</p>

        <h1 className="text-4xl font-light text-gray-900 mb-4 leading-tight">{product.name}</h1>

        <div className="inline-flex items-center gap-1.5 border border-blue-200 rounded-sm px-3 py-1 mb-6 self-start">
          <span className="text-blue-600 text-xs">●</span>
          <span className="text-xs text-blue-700 font-medium tracking-wide">{product.purity} Purity</span>
        </div>

        <p className="text-3xl font-light text-gray-900 mb-8">${product.price.toFixed(2)}</p>

        <p className="text-sm text-gray-500 leading-relaxed mb-10">{product.shortDescription}</p>

        <div className="flex items-center gap-4 mb-6">
          <div className="flex items-center border border-gray-200 rounded-sm">
            <button
              onClick={decrement}
              className="w-10 h-10 flex items-center justify-center text-gray-500 hover:text-gray-900 transition-colors text-lg leading-none"
              aria-label="Decrease quantity"
            >
              −
            </button>
            <span className="w-10 text-center text-sm font-medium text-gray-900">{quantity}</span>
            <button
              onClick={increment}
              className="w-10 h-10 flex items-center justify-center text-gray-500 hover:text-gray-900 transition-colors text-lg leading-none"
              aria-label="Increase quantity"
            >
              +
            </button>
          </div>

          <button
            onClick={handleAdd}
            className={`flex-1 py-3 text-sm font-medium tracking-wide rounded-sm transition-all duration-200 ${
              added ? 'bg-green-600 text-white' : 'bg-blue-600 text-white hover:bg-blue-700'
            }`}
          >
            {added ? '✓ Added to Cart' : 'Add to Cart'}
          </button>
        </div>

        <p className="text-[10px] text-gray-400 tracking-wide mb-8">
          SKU {product.sku} · For Research Use Only · Not for Human Consumption
        </p>

        <LifecycleSignupForm
          compact
          intent="restock"
          source={`product-${product.slug}`}
          productName={product.name}
          title="Get restock + promo alerts"
          description="If this item sells out or preorder inventory opens, we’ll send email updates and optional SMS alerts."
        />
      </div>

      <div className="lg:col-span-2 border-t border-gray-100">
        <div className="flex border-b border-gray-100 max-w-6xl mx-auto px-10 lg:px-16">
          {TABS.map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-6 py-4 text-xs font-medium tracking-widest uppercase transition-colors border-b-2 -mb-px ${
                activeTab === tab
                  ? 'text-blue-600 border-blue-600'
                  : 'text-gray-400 border-transparent hover:text-gray-700'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>

        <div className="max-w-6xl mx-auto px-10 lg:px-16 py-12">
          {activeTab === 'Research' && (
            <div className="max-w-prose">
              <p className="text-sm text-gray-600 leading-[1.85] whitespace-pre-line">{product.description}</p>
            </div>
          )}

          {activeTab === 'Specifications' && (
            <div className="max-w-lg">
              <dl className="divide-y divide-gray-100">
                {Object.entries(product.specifications).map(([key, value]) => (
                  <div key={key} className="py-3 flex gap-6">
                    <dt className="w-44 shrink-0 text-xs font-medium text-gray-500">{key}</dt>
                    <dd className="text-xs text-gray-700">{value}</dd>
                  </div>
                ))}
              </dl>
            </div>
          )}

          {activeTab === 'COA' && (
            <div className="max-w-md">
              <div className="border border-gray-200 rounded-sm p-8 text-center">
                <div className="w-12 h-12 bg-blue-50 rounded-full flex items-center justify-center mx-auto mb-4">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#0078D4" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" />
                    <polyline points="14 2 14 8 20 8" />
                    <line x1="9" y1="13" x2="15" y2="13" />
                    <line x1="9" y1="17" x2="12" y2="17" />
                  </svg>
                </div>
                <p className="text-sm font-medium text-gray-900 mb-2">Certificate of Analysis</p>
                <p className="text-xs text-gray-500 mb-6 leading-relaxed">
                  Each batch is independently tested by a third-party laboratory. COA is included with your order confirmation.
                </p>
                <p className="text-xs text-gray-400">
                  Contact us at{' '}
                  <a href="mailto:research@serenitylabs.com" className="text-blue-600 hover:underline">
                    research@serenitylabs.com
                  </a>{' '}
                  to request a COA for a specific batch.
                </p>
              </div>
            </div>
          )}

          <p className="mt-10 text-[10px] text-gray-400 italic">
            For Research Use Only. These products are not intended for use in humans or animals. Not for diagnostic or therapeutic use.
          </p>
        </div>
      </div>
    </div>
  )
}
