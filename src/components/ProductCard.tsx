'use client'

import Image from 'next/image'
import Link from 'next/link'
import { useState } from 'react'
import { useCart } from '@/context/CartContext'
import type { Product } from '@/types'

interface ProductCardProps {
  product: Product
}

export default function ProductCard({ product }: ProductCardProps) {
  const { addItem } = useCart()
  const [added, setAdded] = useState(false)

  function handleAdd(e: React.MouseEvent) {
    e.preventDefault()
    addItem(product, 1)
    setAdded(true)
    setTimeout(() => setAdded(false), 1600)
  }

  return (
    <article className="group bg-white border border-gray-100 rounded-sm hover:shadow-md hover:-translate-y-0.5 transition-all duration-300">
      {/* Product image */}
      <Link href={`/collection/${product.slug}`} className="block">
        <div className="relative aspect-square bg-gradient-to-br from-slate-50 to-blue-50 overflow-hidden flex items-center justify-center">
          <Image
            src={product.image}
            alt={`${product.name} research product packaging`}
            width={1200}
            height={1200}
            className="h-full w-full object-contain p-4 transition-transform duration-500 group-hover:scale-[1.03]"
            loading="lazy"
          />
          {product.hoverImage ? (
            <Image
              src={product.hoverImage}
              alt=""
              aria-hidden="true"
              width={1200}
              height={1200}
              className="absolute inset-0 h-full w-full object-contain p-4 opacity-0 transition-opacity duration-500 group-hover:opacity-100"
              loading="lazy"
            />
          ) : null}
        </div>
      </Link>

      {/* Details */}
      <div className="p-6">
        <Link href={`/collection/${product.slug}`} className="block group/title">
          <p className="text-[10px] font-medium tracking-[0.15em] uppercase text-blue-600 mb-1.5">
            {product.category}
          </p>
          <h3 className="text-sm font-medium text-gray-900 group-hover/title:text-blue-600 transition-colors mb-1 leading-snug">
            {product.name}
          </h3>
          <p className="text-[10px] text-gray-400 tracking-wide mb-4">{product.purity} Purity</p>
        </Link>

        <div className="flex items-center justify-between">
          <span className="text-base font-light text-gray-900">${product.price.toFixed(2)}</span>
          <button
            onClick={handleAdd}
            className={`text-xs transition-all duration-200 ${
              added
                ? 'text-green-600 font-medium'
                : 'text-blue-600 hover:text-blue-800'
            }`}
          >
            {added ? '✓ Added' : 'Add to Cart'}
          </button>
        </div>
      </div>
    </article>
  )
}
