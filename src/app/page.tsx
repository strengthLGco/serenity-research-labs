'use client';

import Link from 'next/link';
import { useState } from 'react';
import ProductCard from '@/components/ui/ProductCard';
import TrustBar from '@/components/ui/TrustBar';
import products from '@/data/products.json';

export default function Home() {
  const [email, setEmail] = useState('');
  const [newsletterStatus, setNewsletterStatus] = useState<'idle' | 'submitted'>('idle');

  const handleNewsletterSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setNewsletterStatus('submitted');
    setEmail('');
    setTimeout(() => setNewsletterStatus('idle'), 3000);
  };

  const featuredProducts = products.slice(0, 6);
  const categories = [
    { name: 'Recovery', color: '#0078D4', description: 'Healing & restoration' },
    { name: 'Growth', color: '#005A9E', description: 'Growth & development' },
    { name: 'Appearance', color: '#00B4D8', description: 'Aesthetic research' },
    { name: 'Weight Management', color: '#0078D4', description: 'Metabolic studies' },
    { name: 'Accessories', color: '#005A9E', description: 'Research supplies' },
    { name: 'Stacks', color: '#00B4D8', description: 'Combo products' },
  ];

  return (
    <div className="w-full">
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-[#F8FAFC] to-white py-20 md:py-32">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6 leading-tight">
            Purity Above All
          </h1>
          <p className="text-xl md:text-2xl text-gray-600 mb-4">
            99%+ Research-Grade Peptides
          </p>
          <p className="text-lg text-gray-500 mb-8 max-w-2xl mx-auto">
            Laboratory-tested, analytically verified, and backed by scientific research for serious researchers.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/products"
              className="px-8 py-4 bg-[#0078D4] text-white font-semibold rounded-lg hover:bg-[#005A9E] transition-colors text-lg"
            >
              Shop Now
            </Link>
            <Link
              href="/faq"
              className="px-8 py-4 border-2 border-[#0078D4] text-[#0078D4] font-semibold rounded-lg hover:bg-blue-50 transition-colors text-lg"
            >
              Learn More
            </Link>
          </div>
        </div>
      </section>

      {/* Trust Bar */}
      <TrustBar />

      {/* Featured Products */}
      <section className="py-16 md:py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">Featured Products</h2>
            <p className="text-gray-600 text-lg">
              Popular research compounds from our premium collection
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {featuredProducts.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>

          <div className="text-center mt-12">
            <Link
              href="/products"
              className="inline-block px-8 py-3 bg-[#0078D4] text-white font-semibold rounded-lg hover:bg-[#005A9E] transition-colors"
            >
              View All Products
            </Link>
          </div>
        </div>
      </section>

      {/* Why Serenity Section */}
      <section className="py-16 md:py-24 bg-[#F8FAFC]">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">Why Serenity Research Labs?</h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-white rounded-lg p-8 shadow-sm">
              <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
                <span className="text-2xl">✓</span>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">99%+ Purity Verified</h3>
              <p className="text-gray-600">
                Every batch is third-party tested with Certificate of Analysis. We guarantee research-grade quality.
              </p>
            </div>

            <div className="bg-white rounded-lg p-8 shadow-sm">
              <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
                <span className="text-2xl">✓</span>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Science-Backed Selection</h3>
              <p className="text-gray-600">
                Each peptide in our catalog is extensively documented in peer-reviewed scientific literature.
              </p>
            </div>

            <div className="bg-white rounded-lg p-8 shadow-sm">
              <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
                <span className="text-2xl">✓</span>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Fast USA Shipping</h3>
              <p className="text-gray-600">
                Discreet, secure packaging shipped directly to your laboratory from our warehouse.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Category Grid */}
      <section className="py-16 md:py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">Browse by Category</h2>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            {categories.map((category) => (
              <Link
                key={category.name}
                href={`/products?category=${encodeURIComponent(category.name)}`}
                className="bg-white border-2 border-gray-200 rounded-lg p-6 hover:border-[#0078D4] transition-all hover:shadow-md"
              >
                <div className="flex items-start gap-4">
                  <div
                    className="w-12 h-12 rounded-lg flex items-center justify-center flex-shrink-0"
                    style={{ backgroundColor: `${category.color}20` }}
                  >
                    <div
                      className="w-6 h-6 rounded-full"
                      style={{ backgroundColor: category.color }}
                    />
                  </div>
                  <div className="text-left">
                    <h3 className="font-semibold text-gray-900">{category.name}</h3>
                    <p className="text-sm text-gray-500 mt-1">{category.description}</p>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Newsletter Section */}
      <section className="py-16 md:py-24 bg-[#0078D4] text-white">
        <div className="max-w-2xl mx-auto px-4 text-center">
          <h2 className="text-4xl font-bold mb-4">Stay Updated</h2>
          <p className="text-blue-100 mb-8 text-lg">
            Get the latest research updates and new product announcements
          </p>

          <form onSubmit={handleNewsletterSubmit} className="flex flex-col sm:flex-row gap-4">
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="your@email.com"
              required
              className="flex-1 px-4 py-3 rounded-lg text-gray-900 focus:outline-none focus:ring-2 focus:ring-white"
            />
            <button
              type="submit"
              className="px-8 py-3 bg-[#00B4D8] text-white font-semibold rounded-lg hover:bg-[#0098B5] transition-colors"
            >
              Subscribe
            </button>
          </form>

          {newsletterStatus === 'submitted' && (
            <p className="mt-4 text-blue-100">Thank you for subscribing!</p>
          )}
        </div>
      </section>

      {/* Full Disclaimer */}
      <section className="py-12 bg-gray-100 border-t">
        <div className="max-w-7xl mx-auto px-4">
          <div className="bg-white rounded-lg p-8 border border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Research Use Only</h3>
            <p className="text-gray-700 leading-relaxed">
              All products sold by Serenity Research Labs are intended for research and laboratory use only. These products are NOT intended for human consumption, animal consumption, or medical use. All purchasers must be 18 years of age or older. Misuse of these products is strictly prohibited and the seller assumes no responsibility for improper use. These statements have not been evaluated by any regulatory body. Nothing on this website is intended to diagnose, treat, prevent, or cure any disease.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
