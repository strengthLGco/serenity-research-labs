'use client';

import Link from 'next/link';
import { useCart } from '@/context/CartContext';

export default function CartPage() {
  const { items, removeItem, updateQuantity, total } = useCart();

  if (items.length === 0) {
    return (
      <div className="w-full">
        {/* Page Header */}
        <section className="bg-gradient-to-br from-[#F8FAFC] to-white py-16">
          <div className="max-w-7xl mx-auto px-4 text-center">
            <h1 className="text-5xl font-bold text-gray-900 mb-4">Shopping Cart</h1>
          </div>
        </section>

        {/* Empty Cart */}
        <section className="py-24 bg-white">
          <div className="max-w-2xl mx-auto px-4 text-center">
            <div className="mb-6">
              <svg
                className="w-24 h-24 mx-auto text-gray-300"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={1.5}
                  d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"
                />
              </svg>
            </div>
            <h2 className="text-3xl font-bold text-gray-900 mb-4">Your cart is empty</h2>
            <p className="text-gray-600 text-lg mb-8">
              Explore our research-grade peptides and add them to your cart.
            </p>
            <Link
              href="/products"
              className="inline-block px-8 py-4 bg-[#0078D4] text-white font-semibold rounded-lg hover:bg-[#005A9E] transition-colors text-lg"
            >
              Continue Shopping
            </Link>
          </div>
        </section>
      </div>
    );
  }

  return (
    <div className="w-full">
      {/* Page Header */}
      <section className="bg-gradient-to-br from-[#F8FAFC] to-white py-16">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">Shopping Cart</h1>
        </div>
      </section>

      {/* Cart Content */}
      <section className="py-16 md:py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
            {/* Cart Items */}
            <div className="lg:col-span-2">
              <div className="space-y-4">
                {items.map((item) => (
                  <div
                    key={item.id}
                    className="bg-white border border-gray-200 rounded-lg p-6 flex items-center justify-between gap-6"
                  >
                    <div className="flex-grow">
                      <h3 className="text-lg font-semibold text-gray-900 mb-2">{item.name}</h3>
                      <p className="text-gray-600">${item.price.toFixed(2)} each</p>
                    </div>

                    <div className="flex items-center gap-4">
                      <div className="flex items-center border border-gray-300 rounded-lg">
                        <button
                          onClick={() => updateQuantity(item.productId, item.quantity - 1)}
                          className="px-3 py-2 text-gray-600 hover:bg-gray-100"
                        >
                          −
                        </button>
                        <span className="w-12 text-center py-2 border-l border-r border-gray-300">
                          {item.quantity}
                        </span>
                        <button
                          onClick={() => updateQuantity(item.productId, item.quantity + 1)}
                          className="px-3 py-2 text-gray-600 hover:bg-gray-100"
                        >
                          +
                        </button>
                      </div>

                      <p className="text-lg font-semibold text-gray-900 w-24 text-right">
                        ${(item.price * item.quantity).toFixed(2)}
                      </p>

                      <button
                        onClick={() => removeItem(item.productId)}
                        className="text-red-600 hover:text-red-800 font-medium"
                      >
                        Remove
                      </button>
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-8">
                <Link
                  href="/products"
                  className="text-[#0078D4] hover:text-[#005A9E] font-semibold"
                >
                  Continue Shopping
                </Link>
              </div>
            </div>

            {/* Order Summary */}
            <div>
              <div className="bg-[#F8FAFC] border border-gray-200 rounded-lg p-8 sticky top-24">
                <h2 className="text-2xl font-bold text-gray-900 mb-6">Order Summary</h2>

                <div className="space-y-4 mb-6 border-b pb-6">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Subtotal</span>
                    <span className="text-gray-900 font-medium">${total.toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Shipping</span>
                    <span className="text-gray-900 font-medium">Calculated at checkout</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Tax</span>
                    <span className="text-gray-900 font-medium">Calculated at checkout</span>
                  </div>
                </div>

                <div className="mb-8 flex justify-between items-center">
                  <span className="text-xl font-bold text-gray-900">Subtotal</span>
                  <span className="text-2xl font-bold text-gray-900">${total.toFixed(2)}</span>
                </div>

                <Link
                  href="/checkout"
                  className="w-full block text-center px-6 py-4 bg-[#0078D4] text-white font-semibold rounded-lg hover:bg-[#005A9E] transition-colors mb-4"
                >
                  Proceed to Checkout
                </Link>

                <p className="text-xs text-gray-500 text-center">
                  Your information is secure and encrypted
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Disclaimer */}
      <section className="py-12 bg-gray-100 border-t">
        <div className="max-w-7xl mx-auto px-4">
          <div className="bg-white rounded-lg p-8 border border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Important Notice</h3>
            <p className="text-gray-700 leading-relaxed">
              All products in this cart are sold for research and laboratory use only. By proceeding to checkout, you confirm that you are 18 years or older and understand these products are for research purposes only.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
