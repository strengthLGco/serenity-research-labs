'use client';

import Link from 'next/link';
import { useState } from 'react';
import { useCart } from '@/context/CartContext';

export default function CheckoutPage() {
  const { items, total, clearCart } = useCart();
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    street: '',
    city: '',
    state: '',
    zip: '',
  });
  const [agreeAge, setAgreeAge] = useState(false);
  const [agreeUse, setAgreeUse] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!agreeAge || !agreeUse) {
      alert('Please agree to the terms and confirmations');
      return;
    }

    setIsSubmitting(true);

    // Simulate order processing
    setTimeout(() => {
      setIsSubmitted(true);
      clearCart();
      setIsSubmitting(false);
    }, 1500);
  };

  if (!items.length) {
    return (
      <div className="w-full">
        <section className="bg-gradient-to-br from-[#F8FAFC] to-white py-16">
          <div className="max-w-7xl mx-auto px-4 text-center">
            <h1 className="text-5xl font-bold text-gray-900 mb-4">Checkout</h1>
          </div>
        </section>

        <section className="py-24 bg-white">
          <div className="max-w-2xl mx-auto px-4 text-center">
            <p className="text-gray-600 text-lg mb-8">Your cart is empty.</p>
            <Link
              href="/products"
              className="inline-block px-8 py-4 bg-[#0078D4] text-white font-semibold rounded-lg hover:bg-[#005A9E] transition-colors"
            >
              Continue Shopping
            </Link>
          </div>
        </section>
      </div>
    );
  }

  if (isSubmitted) {
    return (
      <div className="w-full">
        <section className="bg-gradient-to-br from-[#F8FAFC] to-white py-16">
          <div className="max-w-7xl mx-auto px-4 text-center">
            <h1 className="text-5xl font-bold text-gray-900 mb-4">Order Confirmed</h1>
          </div>
        </section>

        <section className="py-24 bg-white">
          <div className="max-w-2xl mx-auto px-4 text-center">
            <div className="mb-8">
              <div className="w-20 h-20 mx-auto rounded-full bg-green-100 flex items-center justify-center">
                <svg
                  className="w-10 h-10 text-green-600"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M5 13l4 4L19 7"
                  />
                </svg>
              </div>
            </div>

            <h2 className="text-4xl font-bold text-gray-900 mb-4">Thank you!</h2>
            <p className="text-gray-600 text-lg mb-4">
              Your order has been successfully placed.
            </p>
            <p className="text-gray-600 mb-8">
              A confirmation email with payment instructions will be sent to{' '}
              <strong>{formData.email}</strong> shortly.
            </p>

            <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-8 text-left">
              <h3 className="font-semibold text-blue-900 mb-4">What Happens Next?</h3>
              <ol className="space-y-2 text-blue-800 text-sm">
                <li>1. You will receive a confirmation email with order details</li>
                <li>2. Payment instructions (cryptocurrency or bank transfer) will be provided</li>
                <li>3. Once payment is confirmed, your order will be prepared for shipment</li>
                <li>4. Tracking information will be sent to your email</li>
              </ol>
            </div>

            <div className="bg-amber-50 border border-amber-200 rounded-lg p-6 mb-8">
              <p className="text-amber-900 text-sm">
                <strong>Response Time:</strong> Our team typically responds within 24-48 hours.
                Contact us at <strong>support@serenityresearchlabs.com</strong> if you have any
                questions.
              </p>
            </div>

            <Link
              href="/products"
              className="inline-block px-8 py-4 bg-[#0078D4] text-white font-semibold rounded-lg hover:bg-[#005A9E] transition-colors"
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
          <h1 className="text-5xl font-bold text-gray-900 mb-4">Checkout</h1>
        </div>
      </section>

      {/* Checkout Content */}
      <section className="py-16 md:py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
            {/* Checkout Form */}
            <div className="lg:col-span-2">
              <form onSubmit={handleSubmit} className="space-y-8">
                {/* Contact Information */}
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-6">Contact Information</h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-2">
                        Full Name *
                      </label>
                      <input
                        id="name"
                        type="text"
                        name="name"
                        value={formData.name}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0078D4]"
                      />
                    </div>
                    <div>
                      <label htmlFor="email" className="block text-sm font-medium text-gray-700 mb-2">
                        Email *
                      </label>
                      <input
                        id="email"
                        type="email"
                        name="email"
                        value={formData.email}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0078D4]"
                      />
                    </div>
                    <div>
                      <label htmlFor="phone" className="block text-sm font-medium text-gray-700 mb-2">
                        Phone Number *
                      </label>
                      <input
                        id="phone"
                        type="tel"
                        name="phone"
                        value={formData.phone}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0078D4]"
                      />
                    </div>
                  </div>
                </div>

                {/* Shipping Address */}
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-6">Shipping Address</h2>
                  <div className="space-y-6">
                    <div>
                      <label htmlFor="street" className="block text-sm font-medium text-gray-700 mb-2">
                        Street Address *
                      </label>
                      <input
                        id="street"
                        type="text"
                        name="street"
                        value={formData.street}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0078D4]"
                      />
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                      <div>
                        <label htmlFor="city" className="block text-sm font-medium text-gray-700 mb-2">
                          City *
                        </label>
                        <input
                          id="city"
                          type="text"
                          name="city"
                          value={formData.city}
                          onChange={handleInputChange}
                          required
                          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0078D4]"
                        />
                      </div>
                      <div>
                        <label htmlFor="state" className="block text-sm font-medium text-gray-700 mb-2">
                          State *
                        </label>
                        <input
                          id="state"
                          type="text"
                          name="state"
                          value={formData.state}
                          onChange={handleInputChange}
                          required
                          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0078D4]"
                        />
                      </div>
                      <div>
                        <label htmlFor="zip" className="block text-sm font-medium text-gray-700 mb-2">
                          ZIP Code *
                        </label>
                        <input
                          id="zip"
                          type="text"
                          name="zip"
                          value={formData.zip}
                          onChange={handleInputChange}
                          required
                          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0078D4]"
                        />
                      </div>
                    </div>
                  </div>
                </div>

                {/* Payment Information */}
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-6">Payment</h2>
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                    <p className="text-blue-900 font-medium mb-4">
                      Payment instructions will be sent to your email after order placement.
                    </p>
                    <div className="space-y-4">
                      <div className="bg-white rounded p-4 border border-blue-100">
                        <p className="text-sm font-medium text-gray-900 mb-2">Cryptocurrency</p>
                        <p className="text-xs text-gray-600">Bitcoin and Ethereum accepted</p>
                      </div>
                      <div className="bg-white rounded p-4 border border-blue-100">
                        <p className="text-sm font-medium text-gray-900 mb-2">Bank Transfer</p>
                        <p className="text-xs text-gray-600">International transfers available</p>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Confirmations */}
                <div className="space-y-4 border-t pt-8">
                  <label className="flex items-start gap-4 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={agreeAge}
                      onChange={(e) => setAgreeAge(e.target.checked)}
                      className="w-5 h-5 mt-1 accent-[#0078D4]"
                    />
                    <span className="text-sm text-gray-700">
                      I confirm I am 18 years or older and these products are for research purposes
                      only. I understand these products are NOT for human consumption.
                    </span>
                  </label>

                  <label className="flex items-start gap-4 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={agreeUse}
                      onChange={(e) => setAgreeUse(e.target.checked)}
                      className="w-5 h-5 mt-1 accent-[#0078D4]"
                    />
                    <span className="text-sm text-gray-700">
                      I agree that these research-grade peptides are exclusively for laboratory and
                      research use. I understand the legal implications of misuse.
                    </span>
                  </label>
                </div>

                {/* Submit Button */}
                <button
                  type="submit"
                  disabled={isSubmitting || !agreeAge || !agreeUse}
                  className="w-full px-8 py-4 bg-[#0078D4] text-white font-semibold rounded-lg hover:bg-[#005A9E] transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed text-lg"
                >
                  {isSubmitting ? 'Processing...' : 'Place Order'}
                </button>
              </form>
            </div>

            {/* Order Summary Sidebar */}
            <div>
              <div className="bg-[#F8FAFC] border border-gray-200 rounded-lg p-8 sticky top-24">
                <h2 className="text-2xl font-bold text-gray-900 mb-6">Order Summary</h2>

                <div className="space-y-4 mb-6 border-b pb-6">
                  {items.map((item) => (
                    <div key={item.id} className="flex justify-between">
                      <div>
                        <p className="text-gray-900 font-medium">{item.name}</p>
                        <p className="text-sm text-gray-500">Qty: {item.quantity}</p>
                      </div>
                      <p className="text-gray-900 font-medium">
                        ${(item.price * item.quantity).toFixed(2)}
                      </p>
                    </div>
                  ))}
                </div>

                <div className="space-y-3 mb-6">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Subtotal</span>
                    <span className="text-gray-900 font-medium">${total.toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Shipping</span>
                    <span className="text-gray-900 font-medium">TBD</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Tax</span>
                    <span className="text-gray-900 font-medium">TBD</span>
                  </div>
                </div>

                <div className="border-t pt-4 mb-8 flex justify-between items-center">
                  <span className="text-lg font-bold text-gray-900">Subtotal</span>
                  <span className="text-2xl font-bold text-gray-900">${total.toFixed(2)}</span>
                </div>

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
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Research Use Only Disclaimer</h3>
            <p className="text-gray-700 leading-relaxed text-sm">
              All products purchased from Serenity Research Labs are sold for research and laboratory
              use only. These products are NOT intended for human consumption, animal consumption, or
              medical use. By completing this purchase, you confirm that you are 18 years of age or
              older and understand these products are for research purposes only. Misuse is strictly
              prohibited.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
