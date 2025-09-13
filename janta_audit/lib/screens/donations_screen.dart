import 'package:flutter/material.dart';

class DonationsScreen extends StatefulWidget {
  const DonationsScreen({super.key});

  @override
  State<DonationsScreen> createState() => _DonationsScreenState();
}

class _DonationsScreenState extends State<DonationsScreen> {
  String _selectedFilter = 'All';
  String _searchQuery = '';

  final List<String> _filters = [
    'All',
    'Political Parties',
    'Individual Donors',
    'Corporate Donors',
    'Recent Donations',
    'High Value'
  ];

  // Mock donation data
  final List<Map<String, dynamic>> _donations = [
    {
      'id': '1',
      'donorName': 'ABC Corporation Ltd.',
      'donorType': 'Corporate',
      'amount': '₹50,00,000',
      'recipient': 'Bharatiya Janata Party',
      'date': '2024-01-15',
      'status': 'Verified',
      'source': 'Electoral Bond',
      'category': 'High Value'
    },
    {
      'id': '2',
      'donorName': 'Rajesh Kumar',
      'donorType': 'Individual',
      'amount': '₹25,000',
      'recipient': 'Indian National Congress',
      'date': '2024-01-10',
      'status': 'Verified',
      'source': 'Direct Transfer',
      'category': 'Recent'
    },
    {
      'id': '3',
      'donorName': 'XYZ Industries',
      'donorType': 'Corporate',
      'amount': '₹1,00,00,000',
      'recipient': 'Aam Aadmi Party',
      'date': '2024-01-05',
      'status': 'Under Review',
      'source': 'Electoral Bond',
      'category': 'High Value'
    },
    {
      'id': '4',
      'donorName': 'Priya Sharma',
      'donorType': 'Individual',
      'amount': '₹10,000',
      'recipient': 'Bharatiya Janata Party',
      'date': '2024-01-01',
      'status': 'Verified',
      'source': 'Cash',
      'category': 'Recent'
    },
    {
      'id': '5',
      'donorName': 'DEF Construction',
      'donorType': 'Corporate',
      'amount': '₹75,00,000',
      'recipient': 'Shiv Sena',
      'date': '2023-12-28',
      'status': 'Verified',
      'source': 'Electoral Bond',
      'category': 'High Value'
    },
  ];

  List<Map<String, dynamic>> get _filteredDonations {
    return _donations.where((donation) {
      final matchesSearch = _searchQuery.isEmpty ||
          donation['donorName'].toLowerCase().contains(_searchQuery.toLowerCase()) ||
          donation['recipient'].toLowerCase().contains(_searchQuery.toLowerCase());
      
      final matchesFilter = _selectedFilter == 'All' ||
          donation['donorType'] == _selectedFilter ||
          donation['category'] == _selectedFilter;

      return matchesSearch && matchesFilter;
    }).toList();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Political Donations'),
        backgroundColor: const Color(0xFF1E3A8A),
        elevation: 0,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () {},
          ),
        ],
      ),
      body: Column(
        children: [
          // Header Stats
          Container(
            padding: const EdgeInsets.all(16),
            decoration: const BoxDecoration(
              gradient: LinearGradient(
                colors: [Color(0xFF1E3A8A), Color(0xFF3B82F6)],
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
              ),
            ),
            child: Column(
              children: [
                Row(
                  children: [
                    Expanded(
                      child: _buildStatCard(
                        '₹2.5L Cr',
                        'Total Donations',
                        Icons.account_balance_wallet,
                        Colors.white,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: _buildStatCard(
                        '1,200+',
                        'Donors Tracked',
                        Icons.people,
                        Colors.white,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: _buildStatCard(
                        '25+',
                        'Political Parties',
                        Icons.flag,
                        Colors.white,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
                // Search and Filter
                Row(
                  children: [
                    Expanded(
                      child: TextField(
                        onChanged: (value) => setState(() => _searchQuery = value),
                        decoration: InputDecoration(
                          hintText: 'Search donations...',
                          prefixIcon: const Icon(Icons.search, color: Colors.white),
                          border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                            borderSide: BorderSide(color: Colors.white.withOpacity(0.3)),
                          ),
                          enabledBorder: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                            borderSide: BorderSide(color: Colors.white.withOpacity(0.3)),
                          ),
                          focusedBorder: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                            borderSide: const BorderSide(color: Colors.white, width: 2),
                          ),
                          filled: true,
                          fillColor: Colors.white.withOpacity(0.2),
                          hintStyle: const TextStyle(color: Colors.white70),
                        ),
                        style: const TextStyle(color: Colors.white),
                      ),
                    ),
                    const SizedBox(width: 12),
                    DropdownButton<String>(
                      value: _selectedFilter,
                      dropdownColor: Colors.white,
                      style: const TextStyle(color: Colors.black),
                      items: _filters.map((filter) {
                        return DropdownMenuItem(
                          value: filter,
                          child: Text(filter),
                        );
                      }).toList(),
                      onChanged: (value) => setState(() => _selectedFilter = value!),
                    ),
                  ],
                ),
              ],
            ),
          ),
          
          // Donations List
          Expanded(
            child: _filteredDonations.isEmpty
                ? _buildEmptyState()
                : ListView.builder(
                    padding: const EdgeInsets.all(16),
                    itemCount: _filteredDonations.length,
                    itemBuilder: (context, index) {
                      return _buildDonationCard(_filteredDonations[index]);
                    },
                  ),
          ),
        ],
      ),
    );
  }

  Widget _buildStatCard(String value, String label, IconData icon, Color color) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: color.withOpacity(0.2),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: color.withOpacity(0.3)),
      ),
      child: Column(
        children: [
          Icon(icon, color: color, size: 20),
          const SizedBox(height: 8),
          Text(
            value,
            style: TextStyle(
              color: color,
              fontSize: 16,
              fontWeight: FontWeight.bold,
            ),
          ),
          Text(
            label,
            style: TextStyle(
              color: color.withOpacity(0.8),
              fontSize: 10,
              fontWeight: FontWeight.w500,
            ),
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(
            Icons.search_off,
            size: 64,
            color: Colors.grey[400],
          ),
          const SizedBox(height: 16),
          Text(
            'No donations found',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              color: Colors.grey[600],
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'Try adjusting your search or filters',
            style: TextStyle(
              color: Colors.grey[500],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildDonationCard(Map<String, dynamic> donation) {
    return Card(
      margin: const EdgeInsets.only(bottom: 16),
      elevation: 4,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header Row
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: _getDonorTypeColor(donation['donorType']).withOpacity(0.1),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Icon(
                    _getDonorTypeIcon(donation['donorType']),
                    color: _getDonorTypeColor(donation['donorType']),
                    size: 20,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        donation['donorName'],
                        style: const TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                          color: Color(0xFF1E3A8A),
                        ),
                      ),
                      Text(
                        donation['donorType'],
                        style: TextStyle(
                          fontSize: 12,
                          color: Colors.grey[600],
                        ),
                      ),
                    ],
                  ),
                ),
                _buildStatusChip(donation['status']),
              ],
            ),
            
            const SizedBox(height: 12),
            
            // Amount and Recipient
            Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Amount',
                        style: TextStyle(
                          fontSize: 12,
                          color: Colors.grey[600],
                        ),
                      ),
                      Text(
                        donation['amount'],
                        style: const TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                          color: Colors.green,
                        ),
                      ),
                    ],
                  ),
                ),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Recipient',
                        style: TextStyle(
                          fontSize: 12,
                          color: Colors.grey[600],
                        ),
                      ),
                      Text(
                        donation['recipient'],
                        style: const TextStyle(
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                          color: Color(0xFF1E3A8A),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
            
            const SizedBox(height: 12),
            
            // Details Row
            Row(
              children: [
                Icon(Icons.calendar_today, size: 14, color: Colors.grey[600]),
                const SizedBox(width: 4),
                Text(
                  donation['date'],
                  style: TextStyle(color: Colors.grey[600], fontSize: 12),
                ),
                const SizedBox(width: 16),
                Icon(Icons.payment, size: 14, color: Colors.grey[600]),
                const SizedBox(width: 4),
                Text(
                  donation['source'],
                  style: TextStyle(color: Colors.grey[600], fontSize: 12),
                ),
                const Spacer(),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: _getCategoryColor(donation['category']).withOpacity(0.1),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    donation['category'],
                    style: TextStyle(
                      color: _getCategoryColor(donation['category']),
                      fontSize: 10,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildStatusChip(String status) {
    Color color;
    switch (status.toLowerCase()) {
      case 'verified':
        color = Colors.green;
        break;
      case 'under review':
        color = Colors.orange;
        break;
      case 'pending':
        color = Colors.blue;
        break;
      default:
        color = Colors.grey;
    }

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Text(
        status,
        style: const TextStyle(
          color: Colors.white,
          fontSize: 10,
          fontWeight: FontWeight.bold,
        ),
      ),
    );
  }

  Color _getDonorTypeColor(String type) {
    switch (type.toLowerCase()) {
      case 'corporate':
        return Colors.blue;
      case 'individual':
        return Colors.green;
      default:
        return Colors.grey;
    }
  }

  IconData _getDonorTypeIcon(String type) {
    switch (type.toLowerCase()) {
      case 'corporate':
        return Icons.business;
      case 'individual':
        return Icons.person;
      default:
        return Icons.help;
    }
  }

  Color _getCategoryColor(String category) {
    switch (category.toLowerCase()) {
      case 'high value':
        return Colors.red;
      case 'recent':
        return Colors.blue;
      default:
        return Colors.grey;
    }
  }
}
