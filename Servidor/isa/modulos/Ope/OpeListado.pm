 #!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Articulo
# Ubicación:		Ope
# Descripción: 		Opelistado
#
# Version:				1.00
# Fecha de Release:		28/11/2009
# Autor:				Martha Quinteros
##############################################################################
package Ope::OpeListado;
use strict;
use Std::Fecha;
use Ope::Operacion;
use Tango::Config;
use Spreadsheet::WriteExcel;
use Mail::Sendmail;
use MIME::QuotedPrint;
use MIME::Base64;
#use Std::ComboOpciones;
#use Std::ComboTabla;
#use Std::Numero;
#use Seg::Usuario;
#use Seg::Mensaje;
#use Ope::Config;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_operacion	= shift;
	my $flag_movimiento	= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );
	$object->setProperty('arreglooperaciones', '');
	$object->setProperty('cantoperaciones', '');
	

	if ( $id_operacion ) {
		###$object->getDatosArticulo($id_articulo);
		#OBTENGO INFORMACIÓN DE UNA OPERACION EN PARTICULAR
		$object->ObtengoInfoCabOperacion($id_operacion, $flag_movimiento);
	}
	else {
		#OBTENGO ARREGLO CON TODAS LAS OPERACIONES
		$object->ObtengoInfoCabOperacion('', $flag_movimiento);
	}

	return $object;
}

sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;
	return $object->{$campo};
}

sub ObtengoInfoCabOperacion(){

	my $object			= shift;
	my $id_operacion	= shift;
	my $flag_movimiento	= shift;	# existe para permitir sacar saldos aún si no superan saldo negativo mayor a 1000.
	
	my $operacionaux = Ope::Operacion->new($object->{'CONEXION'}, $id_operacion);
	my $sucursalaux  = Ope::Sucursal->new($object->{'CONEXION'}, $operacionaux->getProperty('id_sucursal'));

	my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    $queryst.="SELECT  ioc.id_operacion,  ";
    $queryst.="		ioc.id_cliente, ";
    $queryst.="		ioc.nro_ext_operacion,  ";
    $queryst.="		ict.cod_client,  ";
    $queryst.="		ict.RAZON_SOCI as desc_cliente,  ";
    $queryst.="		ioc.id_buque,  ";
    $queryst.="		ioc.nro_courier as courier,  ";
	$queryst.="		ioc.id_sucursal,  ";
	$queryst.="		isuc.nombre_sucursal, ";
	$queryst.="		isuc.nombre_empresa, ";
	$queryst.="		isuc.calle,  ";
	$queryst.="		isuc.estado_dir,  ";
	$queryst.="		isuc.phone,  ";
	$queryst.="		isuc.fax,  ";
	$queryst.="		isuc.web_site,  ";
	$queryst.="		pais.nombre as nombre_pais,  ";
	$queryst.= $fechaaux->getSqlServerSelect('oev.fecha', 'fecha_estado') . " ";
    $queryst.="FROM  ";
    $queryst.="	isa_operaciones_evolucion oev,  ";
    $queryst.="	isa_operaciones_cab       ioc, ";
	$queryst.="	isa_sucursales       isuc, ";
	$queryst.="	isa_paises       pais, ";
    $queryst.=   $sucursalaux->getProperty('dblink') . $Tango::Config::tablaclientes . " ict ";
    $queryst.="WHERE ioc.id_operacion 	= oev.id_operacion  ";
    $queryst.="AND   oev.fecha = (SELECT MAX(fecha) ";
    $queryst.="                   FROM isa_operaciones_evolucion evo  ";
    $queryst.="                   WHERE evo.id_operacion = ioc.id_operacion ";
    $queryst.="                   ) ";
    $queryst.="AND   oev.id_estado     = 'SB'  ";
    $queryst.="AND   ioc.gen_reclamo   = 'Y'  ";
	$queryst.="AND   ioc.id_sucursal   = isuc.id_sucursal  ";
	$queryst.="AND   isuc.id_pais  	   = pais.id_pais  ";
	$queryst.="AND   ict.cod_client in ( SELECT ce2.cod_client  ";
	$queryst.="            FROM  comprobantesEmitidos() ce2 ";
	$queryst.="			   WHERE ce2.id_operacion = ioc.id_operacion ";
	$queryst.="			   AND   ce2.id_sucursal  = ioc.id_sucursal ";
	$queryst.="			   GROUP BY ce2.id_sucursal, ce2.cod_client ";
	if ( !$flag_movimiento )
	{
		$queryst.="			   HAVING 1000.0 < sum (ce2.unidades) ";
	}
	$queryst.="			)  ";
		
	if ($id_operacion) {
		$queryst.=" AND ioc.id_operacion = " . $id_operacion;
	}
    $queryst.="  ORDER BY substring( ioc.nro_ext_operacion, 5,2) + substring(ioc.nro_ext_operacion, 1,4) desc  ";
    $queryst.="       , ict.COD_CLIENT DESC  ";
	   		
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Movimientos operaciones submitted : ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($object->{'CONEXION'});
	$queryoperaciones->querymultiple($queryst);

	$object->setProperty('arreglooperaciones', $queryoperaciones->getfilas());
	$object->setProperty('cantoperaciones',	   $queryoperaciones->getcantfilas());
	
}     

sub ArmoArchivos(){

	my $object	= 	shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    
    my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $content_buque 	= "";
	my $content_cliente = "";
	my $content_dolares = 0;
	my $content_date	= "";
	my $content_cbte	= "";
	my $curr_rec		= 0; 
		
	my $operacionant = 0;
	my $buqueant	= "";
	my $courierant	= "";
	my $first_record = 'T';
	my $file_name = ""; 
	my $archivo   = "";
	my $imp_dol_x_cli 	= 0;
	my $operacionaux;
	my $clienteant 		= "";

	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO cant_operaciones ' 
										. $object->getProperty('cantoperaciones') . '<br>');
	## Cliclo de operaciones 
	open F_LOG, "> ../../log/saldosxopexcli.log ";
	
	# Creo los formatos de los campos 
	
	for (my $x_operaciones=0; $x_operaciones < $object->getProperty('cantoperaciones'); $x_operaciones++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO recorro id_operacion ' 
											. $object->{'arreglooperaciones'}[$x_operaciones]->{'id_operacion'}  . '<br>');
		print F_LOG "=================================================================================================\n";
		print F_LOG " Operacion : " . $object->{'arreglooperaciones'}->[$x_operaciones]{'nro_ext_operacion'} . 
		            " Cliente :   " . $object->{'arreglooperaciones'}->[$x_operaciones]{'desc_cliente'} . "\n"; 

		$file_name = 'Saldo_' . $object->{'arreglooperaciones'}[$x_operaciones]->{'nro_ext_operacion'} . 
		                  '_' . $object->{'arreglooperaciones'}[$x_operaciones]->{'cod_client'} .
						  '.xls'; 		
		$archivo   = $Ope::Config::diradjuntosmails  .  $file_name;

		print F_LOG " Archivo --> " . $archivo . "\n";
		
		# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet

		#my $workbook  = Spreadsheet::WriteExcel->new(;
	    #my $worksheet = $workbook->add_worksheet();


		my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 5, 20);
	    $worksheet->set_column(1, 1, 50);
	    $worksheet->set_column(2, 2, 40);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');

	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		## Inserto logo de ISA
		###$worksheet->insert_image('A1', '//isa-agents/datos/SERVIDOR_APACHE/isa/public_html/share/grafs/logoisa.jpg');
		$worksheet->insert_image('A1', 'G:/Servidor/isa/public_html/share/grafs/logoisa.jpg');
		
		my $head_line = 7;
	    $worksheet->write($head_line, 0, 'VESSEL', $header);
	    $worksheet->write($head_line, 1, 'CLIENT', $header);
	    $worksheet->write($head_line, 2, 'INVOICES-CREDITS-ADVANCES', $header);
	    $worksheet->write($head_line, 3, 'DATE'  , $header);
	    $worksheet->write($head_line, 4, 'AMOUNT', $header);
				
		my $fechaaux = Std::Fecha->new();
     
		# Recorro las Lineas
	    my $queryst = "";
	    $queryst.="SELECT ";
		$queryst.=" ce.nombre_buque, ";
		$queryst.=" ce.T_COMP, ce.N_COMP, ce.unidades, ce.pesos, ";
		$queryst.= $fechaaux->getSqlServerSelect('ce.fecha_emis', 'fecha_emis') . " ";
		$queryst.="FROM comprobantesEmitidos() ce  ";
		$queryst.=" WHERE ce.id_operacion  = " . $object->{'arreglooperaciones'}[$x_operaciones]->{'id_operacion'};
		$queryst.=" AND   ce.id_sucursal   = " . $object->{'arreglooperaciones'}[$x_operaciones]->{'id_sucursal'};
		$queryst.=" AND   ce.cod_client    = '" . $object->{'arreglooperaciones'}[$x_operaciones]->{'cod_client'} . "' ";

	    			
		$Std::Config::debugging_digikol->ShowOnDebug('Listado Movimientos para el cliente y operacion : ' . $queryst . '  <br>');                         
		my $querymovim	= Std::Query->new($object->{'CONEXION'});
		$querymovim->querymultiple($queryst);
		my $arreglomovs	= $querymovim->getfilas();		   
		my $cantmovs		= $querymovim->getcantfilas();
		my $rec_line = $head_line;
		my $imp_dol_x_cli 	= 0;

		my $content_buque 	= "";
		my $content_cliente = "";
		my $content_cbte	= "";
		my $content_date	= "";
		my $content_dolares	= "";
				
		for (my $x_movs=0; $x_movs<$cantmovs; $x_movs++)
		{
			$rec_line += 1;
			
				my $tipo_comp = $arreglomovs->[$x_movs]{'T_COMP'};
				if ( ($tipo_comp eq 'REC' ) or ($tipo_comp eq 'NCI' )) {
					$tipo_comp = 'ADV';
				} elsif ($tipo_comp eq 'N/C' ) {
					$tipo_comp = 'C/N';
				} elsif 	($tipo_comp eq 'FAC' ) {
					$tipo_comp = 'INV';
				}
				
				$content_buque 		= $arreglomovs->[$x_movs]{'nombre_buque'};
				$content_cliente  		= $object->{'arreglooperaciones'}[$x_operaciones]->{'desc_cliente'};
				$content_cbte		= $tipo_comp . "." . $arreglomovs->[$x_movs]{'N_COMP'} ; 
				$content_date		= $arreglomovs->[$x_movs]{'fecha_emis'} ; 
				$content_dolares	= $arreglomovs->[$x_movs]{'unidades'} ; 

			    $worksheet->write($rec_line, 0, $content_buque,   $f_text  );
			    $worksheet->write($rec_line, 1, $content_cliente, $f_text );
			    $worksheet->write($rec_line, 2, $content_cbte,    $f_text);
			    $worksheet->write($rec_line, 3, $content_date,    $f_date); 				
			    $worksheet->write($rec_line, 4, $content_dolares, $f_price); 
				$imp_dol_x_cli += $content_dolares;
		}
		
		$rec_line += 1;
	    $worksheet->write($rec_line, 0, '', $header  );
	    $worksheet->write($rec_line, 1, '', $header );
	    $worksheet->write($rec_line, 2, 'Total', $header);
	    $worksheet->write($rec_line, 3, '',    $header); 				
	    $worksheet->write($rec_line, 4, $imp_dol_x_cli, $f_price_head); 			

		# Cierro el Archivo Excel 
		$workbook->close();	
		
		&mandoMail( $object,
					$archivo 
				, $file_name
				, $object->{'arreglooperaciones'}[$x_operaciones]->{'nro_ext_operacion'} 
				, $content_buque
				, $object->{'arreglooperaciones'}[$x_operaciones]->{'courier'}
				);

		# Cierro el Archivo Excel 

	}	## Fin del ciclo de las operaciones	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lismovimientos.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
 } # Fin Funcion  Movimientos

sub mandoMail(){
	my $object				= shift;
	my $p_archivo			= shift;
	my $p_file_name			= shift;
	my $nro_ext_operacion	= shift;
	my $buque				= shift;
	my $courier				= shift;
	
	
	my %mail = (
         from => 'disbursements@isa-agents.com.ar',
         to => 'disbursements@isa-agents.com.ar',
		 cc => 'mquinteros@isa-agents.com.ar',
		 ###from => 'mmq@digikol.com.ar',
         ###to => 'mmq@digikol.com.ar',
		 subject => 'Statement of account :  ' . $buque,
    );


	my $boundary = "====" . time() . "====";
	$mail{'content-type'} = "multipart/mixed; boundary=\"$boundary\"";

	my $message = "\nDear Sir\/Madam, \n\nGood day\n\nPlease be advised that we have sent the FDA for the vessel " . $buque 
					.  " by DHL courier n° " . $courier . "\n\nFor your guidance, please find attached the statement of account for the operation.\n\n"
					. "If you need additional information, do not hesitate to contact us.\n\n\nBest regards, \n\n"
					. "Disbursements Accounts \n" 
					.  $object->getProperty('nombre_empresa') . "\n"
					.  $object->getProperty('calle') . "\n"
					.  $object->getProperty('estado_dir') . " -  " 
					.  $object->getProperty('nombre_pais')  . "\nPhone: " 
					.  $object->getProperty('phone') . "\nFax: "
					.  $object->getProperty('fax')   . "\nEmail: "
					.  $object->getProperty('email')   . "\nWeb Site: " 
					.  $object->getProperty('web_site')   ."\n";
					
					## Argentina
					##	. "Independent Ship Agents S.A. \n"
					##	. "Av. del Libertador 602 - 4th Floor \n"
					##	. "C1001ABT Buenos Aires - Argentina \nPhone: (54 11) 4819-4100 \nFax: (54 11) 4819-4101 \n"
					##	. "Email: disbursements\@isa-agents.com.ar \nWeb Site: www.isa-agents.com.ar \n";
						
	my $file = $p_archivo;
	$Std::Config::debugging_digikol->ShowOnDebug('FILE: ' . $file . '<br>');
	open (F, $file) or die "Cannot read $file: $!";
	binmode F; undef $/;
	$mail{body} = encode_base64(<F>);
	close F;

	$boundary = '--'.$boundary;
$mail{body} = <<END_OF_BODY;
$boundary
Content-Type: text/plain; charset="iso-8859-1"
Content-Transfer-Encoding: quoted-printable
$message
$boundary
Content-Type: application/vnd.ms-excel; name="p_file_name"
Content-Disposition: attachment; filename="$p_file_name"
Content-Transfer-Encoding: base64

$mail{body};
$boundary--
END_OF_BODY

####$mail{Smtp} = 'isaglobal-ex01.isa-agents.com.ar';
$mail{Smtp} = '10.32.2.4';
###$mail{Smtp} = 'smpt.digikol.com.ar';
sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";

} 

1;
