import 'package:flutter/material.dart';
import '../models/project.dart';

class RedFlagCard extends StatelessWidget {
  final AIRedFlag redFlag;

  const RedFlagCard({
    super.key,
    required this.redFlag,
  });

  Color _getFlagTypeColor() {
    switch (redFlag.flagType.toLowerCase()) {
      case 'conflict of interest':
        return Colors.red;
      case 'budget anomaly':
        return Colors.orange;
      case 'negative public sentiment':
        return Colors.purple;
      default:
        return Colors.grey;
    }
  }

  IconData _getFlagTypeIcon() {
    switch (redFlag.flagType.toLowerCase()) {
      case 'conflict of interest':
        return Icons.warning;
      case 'budget anomaly':
        return Icons.attach_money;
      case 'negative public sentiment':
        return Icons.sentiment_dissatisfied;
      default:
        return Icons.flag;
    }
  }

  @override
  Widget build(BuildContext context) {
    final flagColor = _getFlagTypeColor();
    final flagIcon = _getFlagTypeIcon();

    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      elevation: 2,
      child: Container(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: flagColor.withOpacity(0.3), width: 1),
        ),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header
              Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: flagColor.withOpacity(0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Icon(
                      flagIcon,
                      color: flagColor,
                      size: 20,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          redFlag.flagType,
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            color: flagColor,
                            fontSize: 16,
                          ),
                        ),
                        Text(
                          'Confidence: ${(redFlag.confidenceScore * 100).toStringAsFixed(1)}%',
                          style: TextStyle(
                            color: Colors.grey[600],
                            fontSize: 12,
                          ),
                        ),
                      ],
                    ),
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(
                      color: flagColor,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Text(
                      'HIGH RISK',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 10,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ],
              ),
              
              const SizedBox(height: 12),
              
              // Description
              Text(
                redFlag.description,
                style: const TextStyle(
                  fontSize: 14,
                  height: 1.4,
                ),
              ),
              
              const SizedBox(height: 12),
              
              // Footer
              Row(
                children: [
                  Icon(
                    Icons.access_time,
                    size: 14,
                    color: Colors.grey[600],
                  ),
                  const SizedBox(width: 4),
                  Text(
                    _formatDate(redFlag.createdAt),
                    style: TextStyle(
                      color: Colors.grey[600],
                      fontSize: 12,
                    ),
                  ),
                  const Spacer(),
                  TextButton(
                    onPressed: () {
                      _showDetailsDialog(context);
                    },
                    child: const Text(
                      'View Details',
                      style: TextStyle(fontSize: 12),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _showDetailsDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(redFlag.flagType),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              redFlag.description,
              style: const TextStyle(fontSize: 14),
            ),
            const SizedBox(height: 16),
            _buildDetailRow('Confidence Score', '${(redFlag.confidenceScore * 100).toStringAsFixed(1)}%'),
            _buildDetailRow('Detected On', _formatFullDate(redFlag.createdAt)),
            _buildDetailRow('Risk Level', 'High'),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Close'),
          ),
        ],
      ),
    );
  }

  Widget _buildDetailRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 100,
            child: Text(
              '$label:',
              style: const TextStyle(
                fontWeight: FontWeight.w600,
                color: Colors.grey,
                fontSize: 12,
              ),
            ),
          ),
          Expanded(
            child: Text(
              value,
              style: const TextStyle(fontSize: 12),
            ),
          ),
        ],
      ),
    );
  }

  String _formatDate(DateTime date) {
    final now = DateTime.now();
    final difference = now.difference(date);
    
    if (difference.inDays > 0) {
      return '${difference.inDays} day${difference.inDays == 1 ? '' : 's'} ago';
    } else if (difference.inHours > 0) {
      return '${difference.inHours} hour${difference.inHours == 1 ? '' : 's'} ago';
    } else {
      return 'Just now';
    }
  }

  String _formatFullDate(DateTime date) {
    return '${date.day}/${date.month}/${date.year} at ${date.hour}:${date.minute.toString().padLeft(2, '0')}';
  }
}
