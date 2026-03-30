'use client';

import { useState } from 'react';
import { useCart } from '@/context/CartContext';

interface AddToCartSectionProps {
  productId: string;
  productName: string;
  productPrice: number;
}

export default function AddToCartSection({
  productId,
  productName,
  productPrice,
}: AddToCartSectionProps) {
  const { addItem } = useCart();
  const [quantity, setQuantity] = useState(1);
  const [isAdding, setIsAdding] = useState(false);

  const handleAddToCart = () => {
    setIsAdding(true);
    addItem(productId, productName, productPrice, quantity);
    setTimeout(() => setIsAdding(false), 600);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-6">
        <div>
          <label htmlFor="quantity" className="block text-sm font-medium text-gray-700 mb-2">
            Quantity
          </label>
          <div className="flex items-center border border-gray-300 rounded-lg w-fit">
            <button
              onClick={() => setQuantity(Math.max(1, quantity - 1))}
              className="px-4 py-2 text-gray-600 hover:bg-gray-100"
            >
              −
            </button>
            <input
              id="quantity"
              type="number"
              value={quantity}
              onChange={(e) => setQuantity(Math.max(1, parseInt(e.target.value) || 1))}
              className="w-16 text-center border-l border-r border-gray-300 py-2 focus:outline-none"
            />
            <button
              onClick={() => setQuantity(quantity + 1)}
              className="px-4 py-2 text-gray-600 hover:bg-gray-100"
            >
              +
            </button>
          </div>
        </div>

        <div>
          <p className="text-sm text-gray-600 mb-2">Total</p>
          <p className="text-3xl font-bold text-gray-900">
            ${(productPrice * quantity).toFixed(2)}
          </p>
        </div>
      </div>

      <button
        onClick={handleAddToCart}
        className={`w-full px-8 py-4 bg-[#0078D4] text-white font-semibold rounded-lg hover:bg-[#005A9E] transition-all duration-200 text-lg transform ${
          isAdding ? 'scale-95' : ''
        }`}
      >
        {isAdding ? 'Added to Cart!' : 'Add to Cart'}
      </button>

      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <p className="text-sm font-medium text-blue-900">
          For Research Use Only — Not for Human Consumption
        </p>
      </div>
    </div>
  );
}
