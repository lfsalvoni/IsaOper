#!C:\perl\bin\perl.exe -w 
use strict;
use lib qw(/Servidor/isa/modulos);

##############################################################################
# Incluyo Clases
##############################################################################

use warnings;
use CGI::Carp qw(fatalsToBrowser);
use DBI;
use Std::Parametros;
use Std::Forms;
use Std::Template;
use Std::Encripto;



my $DSN = "driver={SQL Server};server=ISAUY-SQL03.isa-agents.com.ar;database=CRMTest_MSCRM;Trusted_Connection=yes"; 
	## $Std::Config::debugging_digikol->ShowOnDebug('En conectoReclamos: ' . $DSN . '<br>');
		
my $db=DBI->connect("dbi:ODBC:$DSN") or die $DBI::errstr;



##my $SQL= "SELECT accountidname FROM  FilteredIncident";
my $SQL= "SELECT Subject FROM  axx_comprobantes";
my $sth = $db->prepare($SQL) ;
$sth->execute;


print "HTTP/1.0 200 OK";
print "Content-type: text/html";

print "<HTML>";
print "<HEAD>";
print "<TITLE>Resultado</TITLE>";
print "</HEAD>";
print "<BODY>";
print "<h2><center>
Ejemplo de conexión a MySQL con script de Perl usando DBI
</center></h2>";
print "<PRE>";



#Se recorre la tabla y se muestran los datos
print "Comprobante: ";
while (my $ref = $sth->fetchrow_arrayref) {
  print $ref->[0] . " - ";
}

#Se desconecta de la base de datos
$sth->finish();
$db->disconnect();

#Se escriben las cabeceras de fin
print "</PRE>";
print "</BODY>";
print "</HTML>";