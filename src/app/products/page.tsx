import { Suspense } from 'react';
import TrustBar from '@/components/ui/TrustBar';
import ProductsClient from '@/components/ui/ProductsClient';

function ProductsLoading() {
  return (
    <section className="py-16 md:py-24 bg-white">
      <div className="max-w-7xl mx-auto px-4">
        <div className="h-10 bg-gray-200 rounded animate-pulse mb-8" />
      </div>
    </section>
  );
}

export default function ProductsPage() {
  return (
    <div className="w-full">
      {/* Page Header */}
      <section className="bg-gradient-to-br from-[#F8FAFC] to-white py-16">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">Our Products</h1>
          <p className="text-xl text-gray-600">
            Research-grade peptides, third-party tested, 99%+ pure
          </p>
        </div>
      </section>

      <TrustBar />

      {/* Products Section */}
      <Suspense fallback={<ProductsLoading />}>
        <ProductsClient />
      </Suspense>

      {/* Disclaimer Section */}
      <section className="py-12 bg-gray-100 border-t">
        <div className="max-w-7xl mx-auto px-4">
          <div className="bg-white rounded-lg p-8 border border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Important Notice</h3>
            <p className="text-gray-700 leading-relaxed">
              All products displayed on this site are sold for research and laboratory use only. These products are NOT intended for human consumption or medical use. By purchasing, you confirm that you are 18 years or older and understand these products are for research purposes only.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
