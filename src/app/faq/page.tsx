'use client';

import { useState } from 'react';

interface FAQ {
  id: number;
  question: string;
  answer: string;
}

export default function FAQPage() {
  const [openId, setOpenId] = useState<number | null>(null);

  const faqs: FAQ[] = [
    {
      id: 1,
      question: 'What is the purity of your products?',
      answer:
        'All Serenity Research Labs products are tested to 99%+ purity. Every batch comes with a Certificate of Analysis (COA) from a third-party laboratory confirming purity, identity, and absence of contaminants. The COA is included with every order.',
    },
    {
      id: 2,
      question: 'Are these products legal?',
      answer:
        'Research-grade peptides are legal to purchase and possess in most jurisdictions when intended for laboratory use only. However, regulations vary by location and intended use. We recommend checking your local laws before purchasing. These products are NOT for human consumption and are sold for research purposes only.',
    },
    {
      id: 3,
      question: 'How are your peptides stored?',
      answer:
        'Our peptides are stored in controlled conditions at appropriate temperatures (typically 2-8°C for most lyophilized compounds). Once received, store your peptides in a cool, dry place or refrigerator as specified on the product information sheet. Most lyophilized peptides remain stable for years when properly stored.',
    },
    {
      id: 4,
      question: 'What payment methods do you accept?',
      answer:
        'We accept cryptocurrency (Bitcoin and Ethereum) and international bank transfers. Payment instructions are provided via email after order placement. All transactions are secure and your financial information is never stored on our servers.',
    },
    {
      id: 5,
      question: 'How long does shipping take?',
      answer:
        'Domestic USA orders typically ship within 2-3 business days. Standard USPS shipping takes 3-7 business days depending on location. International shipping is available and takes 7-14 business days. Expedited and tracked shipping options are available upon request.',
    },
    {
      id: 6,
      question: 'Do you offer refunds or returns?',
      answer:
        'Due to the nature of research products, we do not accept returns of opened or used products. If you receive a defective or mislabeled product, please contact support@serenityresearchlabs.com with photos and proof of purchase within 7 days for resolution.',
    },
    {
      id: 7,
      question: 'What is the difference between lyophilized and liquid peptides?',
      answer:
        'Lyophilized (freeze-dried) peptides are more stable and have a longer shelf life when stored properly. Liquid peptides are pre-dissolved and ready to use but require refrigeration. Both forms are available for select products. Choose based on your laboratory needs and storage capabilities.',
    },
    {
      id: 8,
      question: 'How do I use these products in my research?',
      answer:
        'Peptides can be reconstituted using bacteriostatic water or saline solution (included in most kits). Exact usage depends on your research protocol. We recommend consulting scientific literature and your institutional guidelines. Our support team can provide general reconstitution guidance but cannot advise on specific research applications.',
    },
  ];

  return (
    <div className="w-full">
      {/* Page Header */}
      <section className="bg-gradient-to-br from-[#F8FAFC] to-white py-16">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">Frequently Asked Questions</h1>
          <p className="text-xl text-gray-600">
            Everything you need to know about our products and services
          </p>
        </div>
      </section>

      {/* FAQ Content */}
      <section className="py-16 md:py-24 bg-white">
        <div className="max-w-4xl mx-auto px-4">
          <div className="space-y-4">
            {faqs.map((faq) => (
              <div
                key={faq.id}
                className="border border-gray-200 rounded-lg hover:border-[#0078D4] transition-colors"
              >
                <button
                  onClick={() => setOpenId(openId === faq.id ? null : faq.id)}
                  className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition-colors"
                >
                  <h3 className="text-lg font-semibold text-gray-900 text-left">{faq.question}</h3>
                  <svg
                    className={`w-6 h-6 text-[#0078D4] transition-transform duration-300 flex-shrink-0 ml-4 ${
                      openId === faq.id ? 'transform rotate-180' : ''
                    }`}
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M19 14l-7 7m0 0l-7-7m7 7V3"
                    />
                  </svg>
                </button>

                {openId === faq.id && (
                  <div className="px-6 py-4 border-t border-gray-200 bg-gray-50">
                    <p className="text-gray-700 leading-relaxed">{faq.answer}</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Contact Section */}
      <section className="py-16 md:py-24 bg-[#F8FAFC] border-t">
        <div className="max-w-4xl mx-auto px-4 text-center">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">Didn't find what you're looking for?</h2>
          <p className="text-gray-600 text-lg mb-8">
            Our support team is here to help with any additional questions
          </p>
          <a
            href="/contact"
            className="inline-block px-8 py-4 bg-[#0078D4] text-white font-semibold rounded-lg hover:bg-[#005A9E] transition-colors"
          >
            Contact Support
          </a>
        </div>
      </section>

      {/* Disclaimer */}
      <section className="py-12 bg-gray-100 border-t">
        <div className="max-w-7xl mx-auto px-4">
          <div className="bg-white rounded-lg p-8 border border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Research Use Only</h3>
            <p className="text-gray-700 text-sm leading-relaxed">
              All information provided on this page is for informational purposes only. These products are sold for laboratory research use only and are NOT intended for human consumption or medical use. Always follow your institutional guidelines and applicable laws when conducting research. Serenity Research Labs assumes no responsibility for misuse of these products.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
