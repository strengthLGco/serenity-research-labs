import { notFound } from 'next/navigation';
import Link from 'next/link';
import type { Metadata } from 'next';
import ProductCard from '@/components/ui/ProductCard';
import products from '@/data/products.json';

// Client-side component for add to cart section
import AddToCartSection from '@/components/ui/AddToCartSection';

export async function generateStaticParams() {
  return products.map((product) => ({
    slug: product.slug,
  }));
}

interface Props {
  params: {
    slug: string;
  };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const product = products.find((p) => p.slug === params.slug);

  if (!product) {
    return {
      title: 'Product Not Found',
    };
  }

  return {
    title: `${product.name} - Serenity Research Labs`,
    description: product.description,
  };
}

export default function ProductDetailPage({ params }: Props) {
  const product = products.find((p) => p.slug === params.slug);

  if (!product) {
    notFound();
  }

  const relatedProducts = products
    .filter((p) => p.category === product.category && p.id !== product.id)
    .slice(0, 3);

  return (
    <div className="w-full">
      {/* Breadcrumb */}
      <div className="bg-gray-50 border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center gap-2 text-sm">
            <Link href="/" className="text-gray-600 hover:text-[#0078D4]">
              Home
            </Link>
            <span className="text-gray-400">/</span>
            <Link href="/products" className="text-gray-600 hover:text-[#0078D4]">
              Products
            </Link>
            <span className="text-gray-400">/</span>
            <span className="text-gray-900 font-medium">{product.name}</span>
          </div>
        </div>
      </div>

      {/* Product Detail */}
      <section className="py-12 md:py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-12">
            {/* Product Image */}
            <div className="flex items-center justify-center">
              <div className="w-full aspect-square bg-gradient-to-br from-[#E8F4F8] to-[#D0E8F2] rounded-lg flex items-center justify-center relative overflow-hidden">
                <svg
                  className="w-32 h-32 text-[#0078D4] opacity-30 absolute"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={1.5}
                    d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
                <div className="text-6xl font-bold text-[#0078D4] opacity-40">
                  {product.name
                    .split(' ')
                    .map((word) => word[0])
                    .join('')
                    .substring(0, 2)
                    .toUpperCase()}
                </div>
              </div>
            </div>

            {/* Product Details */}
            <div>
              <div className="mb-6">
                <h1 className="text-4xl font-bold text-gray-900 mb-4">{product.name}</h1>

                <div className="flex flex-wrap gap-3 mb-6">
                  <span className="inline-block px-4 py-2 text-sm font-medium bg-blue-100 text-[#0078D4] rounded-full">
                    {product.category}
                  </span>
                  <span className="inline-block px-4 py-2 text-sm font-medium bg-green-100 text-green-700 rounded-full">
                    {product.purity} Purity
                  </span>
                  <span className="inline-block px-4 py-2 text-sm font-medium bg-amber-100 text-amber-700 rounded-full">
                    In Stock
                  </span>
                </div>

                <p className="text-4xl font-bold text-gray-900 mb-6">${product.price.toFixed(2)}</p>
              </div>

              {/* Add to Cart Section */}
              <AddToCartSection
                productId={product.id}
                productName={product.name}
                productPrice={product.price}
              />

              {/* Description */}
              <div className="mt-12 border-t pt-12">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">About This Product</h2>
                <p className="text-gray-700 leading-relaxed mb-6">{product.description}</p>
              </div>

              {/* Research Summary */}
              <div className="mt-8 bg-[#F8FAFC] border border-gray-200 rounded-lg p-6">
                <h3 className="text-lg font-bold text-gray-900 mb-3">What Does the Research Say?</h3>
                <p className="text-gray-700 leading-relaxed">{product.researchSummary}</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Related Products */}
      {relatedProducts.length > 0 && (
        <section className="py-12 md:py-24 bg-[#F8FAFC] border-t">
          <div className="max-w-7xl mx-auto px-4">
            <h2 className="text-3xl font-bold text-gray-900 mb-12">Related Products</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {relatedProducts.map((relatedProduct) => (
                <ProductCard key={relatedProduct.id} product={relatedProduct} />
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Schema.org Product JSON-LD */}
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            '@context': 'https://schema.org',
            '@type': 'Product',
            name: product.name,
            description: product.description,
            offers: {
              '@type': 'Offer',
              price: product.price.toString(),
              priceCurrency: 'USD',
              availability: 'https://schema.org/InStock',
            },
            aggregateRating: {
              '@type': 'AggregateRating',
              ratingValue: '4.8',
              bestRating: '5',
              worstRating: '1',
              ratingCount: '128',
            },
          }),
        }}
      />
    </div>
  );
}
