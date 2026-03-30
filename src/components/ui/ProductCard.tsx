'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useCart } from '@/context/CartContext';

interface Product {
  id: string;
  name: string;
  slug: string;
  price: number;
  category: string;
  purity: string;
}

export default function ProductCard({ product }: { product: Product }) {
  const { addItem } = useCart();
  const [isAdding, setIsAdding] = useState(false);

  const handleAddToCart = () => {
    setIsAdding(true);
    addItem(product.id, product.name, product.price, 1);
    setTimeout(() => setIsAdding(false), 600);
  };

  // Extract initials for image placeholder
  const initials = product.name
    .split(' ')
    .map((word) => word[0])
    .join('')
    .substring(0, 2)
    .toUpperCase();

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-300 overflow-hidden flex flex-col h-full">
      {/* Image Placeholder */}
      <div className="bg-gradient-to-br from-[#E8F4F8] to-[#D0E8F2] h-48 flex items-center justify-center relative overflow-hidden">
        <svg className="w-16 h-16 text-[#0078D4] opacity-30 absolute" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <div className="text-3xl font-bold text-[#0078D4] opacity-40">{initials}</div>
      </div>

      {/* Content */}
      <div className="p-4 flex flex-col flex-grow">
        <div className="mb-2">
          <h3 className="text-lg font-semibold text-gray-900 line-clamp-2">{product.name}</h3>
        </div>

        <div className="flex flex-wrap gap-2 mb-3">
          <span className="inline-block px-2 py-1 text-xs font-medium bg-blue-100 text-[#0078D4] rounded">
            {product.category}
          </span>
          <span className="inline-block px-2 py-1 text-xs font-medium bg-green-100 text-green-700 rounded">
            {product.purity}
          </span>
        </div>

        <div className="flex-grow" />

        <div className="border-t pt-3 mb-3">
          <p className="text-2xl font-bold text-gray-900">${product.price.toFixed(2)}</p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={handleAddToCart}
            className={`flex-1 px-4 py-2 bg-[#0078D4] text-white font-medium rounded-lg hover:bg-[#005A9E] transition-all duration-200 transform ${
              isAdding ? 'scale-95' : ''
            }`}
          >
            {isAdding ? 'Added!' : 'Add to Cart'}
          </button>
          <Link
            href={`/products/${product.slug}`}
            className="flex-1 px-4 py-2 border-2 border-[#0078D4] text-[#0078D4] font-medium rounded-lg hover:bg-blue-50 transition-colors"
          >
            View
          </Link>
        </div>
      </div>
    </div>
  );
}
