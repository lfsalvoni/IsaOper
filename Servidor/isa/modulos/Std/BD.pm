#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	BD
# Ubicaci�n:		DigikolStd
# Descripci�n: 		Administra las conexiones con la base de datos
# Version:		1.00
# Fecha de Release:	04 de Noviembre de 2005
# Autor:		Diego Arcusin
##############################################################################
package Std::BD;

use strict;

use DBI;

sub conecto {
	my $object = {};
	bless $object;
	my $db=DBI->connect($Std::Config::dsndbi, $Std::Config::usernamedbi, $Std::Config::passworddbi, { RaiseError => 1, AutoCommit => 1}) or die $DBI::errstr;

	$object->{'CONEXION'}=$db;
	
	$db->{LongReadLen} = $Std::Config::maximoblob;
    $db->{LongTruncOk} = 1;
	return  $object;

}


sub conectoPortal {
	my $object = {};
	bless $object;
	my $db=DBI->connect($Std::Config::dsndbiPortal, $Std::Config::usernamedbiPortal, $Std::Config::passworddbiPortal, { RaiseError => 1, AutoCommit => 1}) or die $DBI::errstr;

	$object->{'CONEXION'}=$db;
	
	$db->{LongReadLen} = $Std::Config::maximoblob;
    $db->{LongTruncOk} = 1;
	return  $object;

}

sub conectoApache {
	my $object = {};
	bless $object;
	my $db=DBI->connect($Std::Config::dsndbi_apache, '', '', { RaiseError => 1, AutoCommit => 1}) or die $DBI::errstr;

	$object->{'CONEXION'}=$db;
	
	$db->{LongReadLen} = $Std::Config::maximoblob;
    $db->{LongTruncOk} = 1;
	return  $object;

}

sub conectoRemotoCRM { 
	my $object = {};
	bless $object;
	
	
	my $object = {};
	bless $object;
	my $db=DBI->connect($Std::Config::dsndbiRemCRM, $Std::Config::usernamedbiRemCRM, $Std::Config::passworddbiRemCRM, { RaiseError => 1, AutoCommit => 1}) 
											or die $DBI::errstr;

	$object->{'CONEXION'}=$db;
	
	$db->{LongReadLen} = $Std::Config::maximoblob;
    $db->{LongTruncOk} = 1;
	return  $object;
}


sub conectoPrueba { 
	my $object = {};
	bless $object;
	
	
	my $object = {};
	bless $object;
	my $db=DBI->connect($Std::Config::dsnprueba, $Std::Config::usernameprueba, $Std::Config::passwordprueba, { RaiseError => 1, AutoCommit => 1}) 
											or die $DBI::errstr;

	$object->{'CONEXION'}=$db;
	
	$db->{LongReadLen} = $Std::Config::maximoblob;
    $db->{LongTruncOk} = 1;
	return  $object;
}

sub conexion {
	my $object = shift;
	
	return  $object->{'CONEXION'};
}



1;
