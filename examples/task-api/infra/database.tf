resource "aws_db_subnet_group" "lab" {
  name = "task-api-lab"
  subnet_ids = aws_subnet.db[*].id
}
resource "aws_db_instance" "lab" {
  identifier = "task-api-lab"
  engine = "mysql"
  instance_class = "db.t4g.micro"
  allocated_storage = 20
  storage_encrypted = true
  db_name = "taskdb"
  username = "taskadmin"
  manage_master_user_password = true
  db_subnet_group_name = aws_db_subnet_group.lab.name
  vpc_security_group_ids = [aws_security_group.db.id]
  publicly_accessible = false
  backup_retention_period = 1
  skip_final_snapshot = false
  final_snapshot_identifier = "task-api-lab-final"
  deletion_protection = true
}
